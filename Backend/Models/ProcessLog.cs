using System;
using MongoDB.Bson;
using MongoDB.Bson.Serialization.Attributes;

namespace ArchSentinel.Backend.Models
{
    public class ProcessLog
    {
        [BsonId]
        [BsonRepresentation(BsonType.ObjectId)]
        public string? Id { get; set; }

        public int Pid { get; set; }

        public int Uid { get; set; }

        public string Command { get; set; } = string.Empty;

        public DateTime Timestamp { get; set; }

        public bool IsSuspicious { get; set; }
    }
}
