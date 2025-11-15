
---

## 1. Heavy Side-Effects per Request  
### Problem  
Side-effects such as logging, analytics, or third-party calls can block the request thread and degrade API latency.

### Mitigation Matrix  

| Technique | What it does | Recommended Tooling |
|---|---|---|
| **Background Tasks** | Runs heavy work after the HTTP response is sent | FastAPI `BackgroundTasks` |
| **Message Queue** | Fully decouples processing from the request path | Redis Queue, RabbitMQ |
| **Async/Await** | Keeps the event loop non-blocking for I/O-bound work | FastAPI async endpoints |
| **Caching** | Reuses expensive or frequent results | Redis |

> ✅ **Example**: `record_view_and_increment_background` already uses `BackgroundTasks` to avoid delaying the redirect.

---

## 2. Moving to Multi-Instance Architecture  

### Technical Requirements  

| Area | Requirement | Notes |
|---|---|---|
| **Database** | External + pooled connections | SQLAlchemy + PostgreSQL/MySQL |
| **Cache** | Shared state between pods | Redis Cluster |
| **Storage** | Shared file/object storage | S3 or NFS |
| **Logging** | Centralized logs | ELK or Fluent Bit |
| **Load Balancer** | Traffic distribution | Nginx / HAProxy |

### Design Principles  
- **Stateless**: No local state on any instance.  
- **Session Management**: Redis-backed sessions.  
- **Schema Sync**: Alembic migrations run once and apply to all instances.

### Risks & Remedies  

| Risk | Remedy |
|---|---|
| **Race Conditions** | Distributed locks (Redis) or optimistic locking |
| **Data Inconsistency** | DB transactions + eventual-consistency patterns |
| **Debugging Complexity** | Centralized logging via Fluent Bit → ELK |

> 🔍 **Fluent Bit Snippet**  
> Collects logs from `logs/link_access.log` and ships them to the central stack.

---

## 3. Surviving Traffic Spikes (e.g., Marketing Campaign)  

### Decisions Already Made  

| Area | Action |
|---|---|
| **Database** | Indexes on `shorten_link` & `link_id`, connection pooling, read replicas |
| **Cache** | Redis for link objects & stats, rate-limiting to prevent abuse |
| **Background Work** | View counting via background task or queue |

### Additional High-Load Tactics  

| Tactic | Description |
|---|---|
| **Horizontal Scaling** | Kubernetes HPA for auto-scaling pods |
| **Database Sharding** | Shard by hash of `short_code` |
| **Monitoring** | Prometheus + Grafana dashboards & alerts |

### Roll-out Strategy  
1. **Monitoring First**: All metrics and alerts must be live before the campaign.  
2. **Gradual Rollout**: Start with low traffic, ramp up slowly.  
3. **Failover Plan**: Stand-by instances and DB replicas ready.  
4. **Rollback Plan**: One-command rollback in case of issues.

---

### Pre-Release Checklist  
- [ ] All endpoints are async.  
- [ ] Heavy tasks moved to background or queue.  
- [ ] Redis cache & session store deployed.  
- [ ] Fluent Bit → ELK pipeline verified.  
- [ ] Load balancer & auto-scaling tested.  
- [ ] Prometheus alerts for latency & error rate configured.