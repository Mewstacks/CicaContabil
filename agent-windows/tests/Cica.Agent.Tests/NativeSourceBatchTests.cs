using Cica.Agent.Service;
using Xunit;

namespace Cica.Agent.Tests;

// D-531: the source queue is drained in bounded batches and stops at the first failure.
public sealed class NativeSourceBatchTests
{
    private sealed class StepClock : TimeProvider
    {
        internal TimeSpan Now;
        public override long TimestampFrequency => TimeSpan.TicksPerSecond;
        public override long GetTimestamp() => Now.Ticks;
    }

    private static Func<CancellationToken, Task<NativeSourceOutcome>> Queue(
        StepClock clock, double seconds, List<NativeSourceOutcome> outcomes, List<int> calls)
        => _ =>
        {
            clock.Now += TimeSpan.FromSeconds(seconds);
            calls.Add(calls.Count);
            return Task.FromResult(calls.Count <= outcomes.Count
                ? outcomes[calls.Count - 1] : NativeSourceOutcome.Idle);
        };

    private static List<NativeSourceOutcome> Completed(int count)
        => Enumerable.Repeat(NativeSourceOutcome.Completed, count).ToList();

    [Fact]
    public async Task AShortQueueIsReadInOneBatchAndThenWaits()
    {
        var clock = new StepClock();
        var calls = new List<int>();
        Assert.False(await new NativeSourceBatch(clock)
            .RunAsync(Queue(clock, 4, Completed(5), calls), CancellationToken.None));
        Assert.Equal(6, calls.Count); // five reads and the empty answer
    }

    [Fact]
    public async Task ALongQueueReturnsToTheControlCycleWithoutTheIdleMinute()
    {
        var clock = new StepClock();
        var calls = new List<int>();
        var batch = new NativeSourceBatch(clock);
        var next = Queue(clock, 4, Completed(41), calls);
        int batches = 1;
        while (await batch.RunAsync(next, CancellationToken.None)) batches++;
        Assert.Equal(42, calls.Count);
        Assert.Equal(6, batches); // eight reads (32 s) per batch
        Assert.True(clock.Now < TimeSpan.FromMinutes(3));
    }

    [Fact]
    public async Task FastReadsAreAlsoBounded()
    {
        var clock = new StepClock();
        var calls = new List<int>();
        Assert.True(await new NativeSourceBatch(clock)
            .RunAsync(Queue(clock, 0, Completed(100), calls), CancellationToken.None));
        Assert.Equal(NativeSourceBatch.MaximumJobs, calls.Count);
    }

    [Fact]
    public async Task AFailureEndsTheBatchSoTheQueueIsNotBurned()
    {
        var clock = new StepClock();
        var calls = new List<int>();
        var outcomes = Completed(2);
        outcomes.Add(NativeSourceOutcome.Failed);
        outcomes.AddRange(Completed(5));
        Assert.False(await new NativeSourceBatch(clock)
            .RunAsync(Queue(clock, 1, outcomes, calls), CancellationToken.None));
        Assert.Equal(3, calls.Count);
    }

    [Fact]
    public async Task CommunicationErrorsAndCancellationLeaveTheBatch()
    {
        var batch = new NativeSourceBatch();
        await Assert.ThrowsAsync<HttpRequestException>(() => batch.RunAsync(
            _ => throw new HttpRequestException("synthetic"), CancellationToken.None));
        using var stopped = new CancellationTokenSource();
        stopped.Cancel();
        await Assert.ThrowsAnyAsync<OperationCanceledException>(() => batch.RunAsync(
            _ => Task.FromResult(NativeSourceOutcome.Completed), stopped.Token));
    }
}
