namespace Cica.Agent.Service;

internal enum NativeSourceOutcome { Idle, Completed, Failed }

// D-531: drains the source queue one job at a time. Every batch is bounded so the Worker
// returns to its authenticated control cycle; only the idle minute is omitted between batches.
// Anything but an accepted read ends the batch and restores the idle cadence, so an
// unavailable Domínio never marks the whole queue as failed within seconds.
internal sealed class NativeSourceBatch(TimeProvider? clock = null)
{
    internal const int MaximumJobs = 20;
    internal static readonly TimeSpan MaximumDuration = TimeSpan.FromSeconds(30);
    private readonly TimeProvider _clock = clock ?? TimeProvider.System;

    /// <returns>True when the limit ended the batch, so more jobs may be waiting.</returns>
    internal async Task<bool> RunAsync(
        Func<CancellationToken, Task<NativeSourceOutcome>> next, CancellationToken token)
    {
        long started = _clock.GetTimestamp();
        for (int jobs = 0; jobs < MaximumJobs; jobs++)
        {
            token.ThrowIfCancellationRequested();
            if (await next(token) != NativeSourceOutcome.Completed) return false;
            if (_clock.GetElapsedTime(started) >= MaximumDuration) break;
        }
        return true;
    }
}
