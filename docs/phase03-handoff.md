# Omega-Gateway | راهنمای بازبینی ژپتو

فاز سوم در حد نمونهٔ آزمایشگاهی به بازبینی رسیده است. چهار شاخهٔ phase03 به مقصد main را کنار هم بررسی کنید. برای بازسازی محلی چهار مخزن را با نام‌های زیر در یک پوشهٔ مشترک قرار دهید.

- [Omega-Gateway #1](https://github.com/OmegaShell/Omega-Gateway/pull/1) · [تغییرات فاز سوم](https://github.com/OmegaShell/Omega-Gateway/commit/6f316a5)
- [OmegaIota #1](https://github.com/OmegaShell/OmegaIota/pull/1) · [تغییرات فاز سوم](https://github.com/OmegaShell/OmegaIota/commit/4ca721f)
- [OmegaPhi #1](https://github.com/OmegaShell/OmegaPhi/pull/1) · [تغییرات فاز سوم](https://github.com/OmegaShell/OmegaPhi/commit/9e3d758)
- [rpcnode.ir #1](https://github.com/OmegaShell/rpcnode.ir/pull/1) · [تغییرات فاز سوم](https://github.com/OmegaShell/rpcnode.ir/commit/bb79ddf)

در Iota و Phi اختلاف با main شامل تاریخچهٔ گردآوری منابع است. برای تشخیص تغییرات این فاز از پیوندهای کامیت بالا استفاده کنید.

## جریان درخواست و تصمیم معماری

rpcnode.ir درخواست گفتگو را به Gateway می‌فرستد. Gateway از Iota برای هویت و مجوز، از Phi برای رزرو و تسویه و از OpenCode برای اجرای مدل استفاده می‌کند. گفتگو و دفتر مصرف در دو فایل SQLite مستقل نگهداری می‌شوند.

در ai/server.py پیش از اجرای OpenCode، هویت و مجوز محصول و مدل و مالکیت گفتگو بررسی می‌شود. دسترسی مدیر مجوز جدا دارد. رزرو Phi پیش از تولید پاسخ انجام می‌شود. متن به‌صورت قطعات UTF-8 برمی‌گردد و ذخیرهٔ جفت پیام به دریافت پاسخ و آمار وابسته است.

## شواهد و روش بررسی

در ai ابتدا README.md، AUDIT.md، ENGINE.md و ADMIN.md را ببینید. با OpenCode و ارائه‌دهندهٔ ساختگی `python3 test_engine.py` را مستقیم اجرا کنید. unittest برای این اسکریپت صفر آزمون یافت. با محیط محلی README، smoke.py و browser_live.py را اجرا کنید و دسترسی متقابل و بازیابی گفتگو را بسنجید.

در بازبینی تحویل روی omega-chain چهار آزمون واحد Iota و Phi و بررسی نحوی JavaScript موفق شدند. آزمون مستقل موتور و مرورگر در این نوبت تأیید نشدند.

طبق [گزارش آزمایش قبلی](https://github.com/OmegaShell/Omega-Gateway/blob/6f316a5fd47ecd1b872f01e5e56fc8adc467769e/ai/README.md)، دو حساب محلی، منع خواندن و حذف گفتگوی دیگری، سهمیه، منع درخواست تکراری، OpenCode با SmolLM2 و بازیابی گفتگو پس از بازخوانی مرورگر آزموده شدند. کیفیت مدل ارزیابی نشد. Keycloak، OpenFGA و OpenMeter فقط با شبیه‌سازی بررسی شدند.

## موارد باز

دو پایگاه SQLite تراکنش مشترک ندارند. replay رکوردهای pending دارای نتیجه را تسویه می‌کند. پس از توقف ناگهانی، held بدون نتیجه را با شناسهٔ درخواست تطبیق دهید. کلید تکرار می‌تواند از کاربر برسد و دامنهٔ یکتایی آن میان حساب‌ها نیازمند بررسی است.

این نسخه برای عرضهٔ عمومی آماده نیست. Basic فقط روی loopback مجاز است. ابزارها باید بسته بمانند تا جداسازی در سطح سیستم‌عامل و مجوز اجرای ابزارها بررسی شود. آزمون زندهٔ سه سرویس خارجی و تأیید محیط staging باقی مانده است.

## Current live verification — supersedes earlier mock-only results

[Pages](https://omegashell.github.io/omega-phase03-preview/) · [Iota](https://omegashell.omegadn.ir/lab/phase03/iota/) · [Phi](https://omegashell.omegadn.ir/lab/phase03/finance/) · [Accounting](https://omegashell.omegadn.ir/lab/phase03/phi/)

Both lab principals logged in, used SmolLM2, recovered history on reload, saved preferences and logged out. Unknown model denied (403), foreign chat hidden (404), logged-out API denied (401). Iota and Phi matched on mobile Chromium at 390 CSS px. The final OpenMeter subject totals were 5 and 2 successful requests with 95 and 98 trial units remaining. These are test snapshots. Live Keycloak, OpenFGA and OpenMeter replace the previous mocked service boundaries in this lab. Payment, invoicing, wallet ownership and production SSO remain unverified. The existing accounting app rendered for both accounts. Its ledger stays separate.
