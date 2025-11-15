
---

# راهنمای مقیاس‌پذیری سرویس کوتاه‌کننده لینک  


---

## ۱. بهینه‌سازی عملیات سنگین در هر درخواست  
### مشکل  
برخی عملیات جانبی (مثل لاگ‌گیری، ارسال داده به سرویس‌های خارجی یا آپدیت آمار) ممکن است در هر درخواست زمان‌بر باشند و سرعت پاسخ‌دهی API را کاهش دهند.

### راهکارها  
| روش | توضیح | ابزار پیشنهادی |
|---|---|---|
| **Background Tasks** | اجرای عملیات سنگین پس از ارسال پاسخ HTTP | FastAPI `BackgroundTasks` |
| **Message Queue** | جداسازی کامل پردازش از درخواست اصلی | Redis Queue, RabbitMQ |
| **Async/Await** | جلوگیری از بلاک شدن threadها در عملیات I/O | FastAPI async endpoints |
| **Caching** | ذخیره‌ی نتایج پرتکرار برای کاهش query | Redis |

> ✅ **نمونه**: در کد فعلی، `record_view_and_increment_background` با استفاده از `BackgroundTasks` اجرا می‌شود تا تاخیر پاسخ به حداقل برسد.

---

## ۲.  Multi-Instance  

### الزامات فنی  
| حوزه | نیازمندی | توضیح |
|---|---|---|
| **Cache** | اشتراک‌گذاری state بین instanceها | Redis Cluster |
| **Logging** | متمرکزسازی لاگ‌ها | ELK یا Fluent Bit |
| **Load Balancer** | توزیع ترافیک | Nginx / HAProxy |

### اصول طراحی  
- **Stateless بودن**: هیچ داده‌ای در حافظه‌ی local instance ذخیره نشود.  
- **Session Management**: استفاده از Redis برای session sharing.  
- **Migration**: همگام‌سازی schema با Alembic.

### ریسک‌ها و راهکارها  
| ریسک | راهکار |
|---|---|
| **Race Condition** | استفاده از distributed lock (Redis) یا optimistic locking |
| **Data Inconsistency** | ترنزاکشن دیتابیس + الگوهای eventual consistency |
| **Debugging دشوار** | لاگ‌گیری متمرکز با Fluent Bit → ELK |

> 🔍 **نمونه Fluent Bit**  
> اگر لاگ‌ها در `logs/link_access.log` نوشته شوند، Fluent Bit آن‌ها را جمع‌آوری و به سیستم مرکزی ارسال می‌کند.

---

## ۳. مدیریت ترافیک سنگین (مثال: کمپین تبلیغاتی)  

### تصمیمات اتخاذشده  
| حوزه | اقدام |
|---|---|
| **Database** | ایندکس روی `shorten_link` و `link_id`، connection pooling، read replicas |
| **Cache** | Redis برای لینک‌ها و آمار، rate limiting برای جلوگیری از abuse |
| **Background Processing** | ثبت بازدیدها با background task یا queue |

### اقدامات پیشنهادی برای لود بالا  
| روش | توضیح |
|---|---|
| **Horizontal Scaling** | Kubernetes HPA برای scale خودکار |
| **Database Sharding** | تقسیم داده‌ها بر اساس hash از `short_code` |
| **Monitoring** | Prometheus + Grafana برای متریک‌ها و هشدارها |

### استراتژی اجرا  
1. **Monitoring First**: قبل از کمپین، تمام متریک‌ها و هشدارها فعال شوند.  
2. **Rollout تدریجی**: تست با ترافیک کم و افزایش تدریجی.  
3. **Failover Plan**: instance و دیتابیس backup آماده باشد.  
4. **Rollback Plan**: امکان بازگشت سریع در صورت بروز مشکل.

---

### چک‌لیست نهایی قبل از ریلیز  
- [ ] تمام endpoint‌ها async هستند.  
- [ ] Background tasks یا queue برای عملیات سنگین پیاده‌سازی شده.  
- [ ] Redis برای cache و session sharing راه‌اندازی شده.  
- [ ] لاگ‌گیری متمرکز با Fluent Bit فعال است.  
- [ ] Load balancer و auto-scaling تست شده‌اند.  
- [ ] هشدارهای Prometheus برای latency و error rate تنظیم شده‌اند.  

