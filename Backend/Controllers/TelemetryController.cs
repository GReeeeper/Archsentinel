using Microsoft.AspNetCore.Mvc;
using ArchSentinel.Backend.Models;
using MongoDB.Driver;
using MongoDB.Bson;
using System.Collections.Generic;
using System.Threading.Tasks;

namespace ArchSentinel.Backend.Controllers
{
    [ApiController]
    [Route("api/[controller]")]
    public class TelemetryController : ControllerBase
    {
        private readonly IMongoCollection<ProcessLog> _logsCollection;
        private static readonly List<string> SuspiciousKeywords = new List<string> { "nc", "nmap", "bash" };

        public TelemetryController()
        {
            // Ideally, specific connection logic should be in a Service or Dependency Injection setup (Program.cs).
            // For this PoC, we initialize it here or assume a singleton client.
            // Replace connection string with your actual configuration.
            var client = new MongoClient("mongodb://localhost:27017");
            var database = client.GetDatabase("ArchSentinelDB");
            _logsCollection = database.GetCollection<ProcessLog>("ProcessLogs");
        }

        [HttpPost]
        public async Task<IActionResult> Post([FromBody] ProcessLog log)
        {
            if (log == null)
            {
                return BadRequest("Invalid data");
            }

            // Simple basic detection logic
            // Check if Command contains any suspicious keywords
            bool isSuspicious = SuspiciousKeywords.Exists(k => log.Command.Contains(k, StringComparison.OrdinalIgnoreCase));
            log.IsSuspicious = isSuspicious;

            // Ensure Timestamp is set if not provided correctly
            if (log.Timestamp == default) 
            {
                log.Timestamp = DateTime.UtcNow;
            }

            try
            {
                await _logsCollection.InsertOneAsync(log);
                return Ok(new { Message = "Log received", Suspicious = isSuspicious });
            }
            catch (Exception ex)
            {
                // In production, log this error propertly
                return StatusCode(500, $"Internal Server Error: {ex.Message}");
            }
        }

        [HttpGet]
        public async Task<ActionResult<List<ProcessLog>>> Get()
        {
            var logs = await _logsCollection.Find(new BsonDocument()).SortByDescending(l => l.Timestamp).Limit(100).ToListAsync();
            return logs;
        }
    }
}
