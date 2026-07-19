# Hostinger VPS Deployment Guide

## المتطلبات الأساسية
- Hostinger VPS مع Ubuntu 20.04 أو أحدث
- Docker و Docker Compose مثبتين
- نطاق موجه للخادم (اختياري)

## خطوات النشر

### 1. تحميل المشروع
```bash
git clone <your-repository-url>
cd financial-draft-system
```

### 2. إعداد Environment Variables
```bash
cp config/production.env.example config/production.env
```
عدّل `config/production.env`:
```
APP_ENV=production
DATABASE_URL=postgresql://fds_user:secure_password@postgres-host:5432/fds_prod
POSTGRES_HOST=postgres-host
POSTGRES_PORT=5432
POSTGRES_DB=fds_prod
POSTGRES_USER=fds_user
POSTGRES_PASSWORD=secure_password
UPLOADS_DIR=uploads
SESSION_SECRET_KEY=<generate-long-random-secret>
```

### 3. بناء وتشغيل الحاويات
```bash
docker-compose up -d --build
```

### 4. التحقق من التشغيل
```bash
docker-compose logs app
curl http://localhost:8000
```

### 5. إعداد Nginx (اختياري للإنتاج)
```nginx
server {
    listen 80;
    server_name your-domain.com;
    
    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

## أوامر إدارة
- **إعادة تشغيل:** `docker-compose restart app`
- **عرض السجلات:** `docker-compose logs -f app`
- **إيقاف:** `docker-compose down`
- **تحديث:** `git pull && docker-compose up -d --build`

## المجلدات المهمة
- data: مجلد البيانات (PostgreSQL data volume)
- uploads: الملفات المرفوعة
- static: الملفات الثابتة

## ملاحظات أمنية
- غيّر `SESSION_SECRET_KEY` لقيمة عشوائية طويلة
- تأكد من صلاحيات المجلدات
- استخدم HTTPS في الإنتاج
- عمل نسخ احتياطية دورية لمجلد data
