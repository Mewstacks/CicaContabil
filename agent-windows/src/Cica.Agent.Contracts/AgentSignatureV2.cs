using System.Security.Cryptography;
using System.Text;

namespace Cica.Agent.Service;

/// Assinatura v2 dos pontos do agente (D-446, D-447). A v1 assina só `timestamp.corpo`: um
/// pedido capturado vale por 5 minutos e em qualquer rota que aceite o mesmo corpo. A v2 amarra
/// o pedido ao método, ao caminho, ao agente e a um nonce que o Hub não aceita de novo:
///
///     cica-agent-v2 \n MÉTODO \n caminho \n id do agente \n timestamp \n nonce \n sha256(corpo)
///
/// HMAC-SHA256 com o segredo do agente, hex minúsculo. O vetor fixo de
/// `AgentSignatureV2Tests` é o mesmo do Hub (`tests/test_mcp_f3_security.py`) e do agente Python
/// de diagnóstico (`dominio-mcp/tests/test_agent.py`).
internal static class AgentSignatureV2
{
    internal const string Prefix = "cica-agent-v2";
    internal const string SignatureHeader = "X-Hub-Agent-Signature-V2";
    internal const string NonceHeader = "X-Hub-Agent-Nonce";

    internal static string Sign(
        string secret, string method, string path, string agentId, string timestamp, string nonce,
        ReadOnlySpan<byte> body)
    {
        string bodyHash = Convert.ToHexString(SHA256.HashData(body)).ToLowerInvariant();
        string message = string.Join('\n',
            Prefix, method.ToUpperInvariant(), path, agentId, timestamp, nonce, bodyHash);
        return Convert.ToHexString(HMACSHA256.HashData(
            Encoding.UTF8.GetBytes(secret), Encoding.UTF8.GetBytes(message))).ToLowerInvariant();
    }

    /// 24 caracteres de `A-Z a-z 0-9 _ -` (o Hub aceita de 16 a 64).
    internal static string NewNonce() =>
        Convert.ToBase64String(RandomNumberGenerator.GetBytes(18))
            .Replace('+', '-').Replace('/', '_');
}
