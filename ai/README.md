# Omega AI | نمونه آزمایشگاهی فاز ۳

تصمیم و مقایسه در AUDIT.md، موتور در ENGINE.md، پنل در ADMIN.md، هویت در OmegaIota/docs/phase03.md و مالی در OmegaPhi/PHI.md ثبت شده است. رابط از پیشخوان و دارایی‌های موجود استفاده می‌کند. مسیر GitHub Pages همچنان نسخه قبلی را اجرا می‌کند. هیچ مقصد عملیاتی تغییر نکرد.

## اجرای محلی روی Linux x64

از ریشه ZIP استخراج‌شده با Python 3.12.14 و npm اجرا کنید. تنظیمات زیر رمز تصادفی برای دو حساب محلی تولید می‌کند. فقط در پایانه خصوصی مشاهده کنید. برای استفاده دوباره، مقادیر را در مدیر اسرار نگه دارید.

    npm install --prefix "$HOME/.omega-cli" --ignore-scripts --save-exact opencode-linux-x64@1.19.6
    export OMEGA_OPENCODE="$HOME/.omega-cli/node_modules/opencode-linux-x64/bin/opencode"
    export PYTHONPATH="$PWD/OmegaIota:$PWD/OmegaPhi"
    export IOTA_USERS=$(python -c 'import secrets,json;print(json.dumps({u:secrets.token_hex(16) for u in ["alice","bob"]}))')
    export IOTA_ADMINS=alice
    echo "$IOTA_USERS"
    umask 077
    mkdir -p "$HOME/.omega-lab"
    export CHAT_DB="$HOME/.omega-lab/chat.sqlite" PHI_DB="$HOME/.omega-lab/phi.sqlite"
    export MODELS=smollm OMEGA_MODEL_URL=http://127.0.0.1:11434/v1
    python Omega-Gateway/ai/server.py

آدرس http://127.0.0.1:8080/ و مسیرهای /ai.html و /admin و /health در دسترس‌اند. سلامت فقط وضعیت پردازش را نشان می‌دهد. برای مدل واقعی سازگار با OpenAI نام و URL را تغییر دهید. برای بازسازی تست ما در ترمینال دوم داخل Omega-Gateway/ai با Node 24.22.3 اجرا کنید.

    npm install --ignore-scripts --save-exact node-llama-cpp@3.14.5
    curl -fL https://huggingface.co/bartowski/SmolLM2-135M-Instruct-GGUF/resolve/main/SmolLM2-135M-Instruct-Q4_K_M.gguf -o model.gguf
    sha256sum -c model.sha256
    node lab-provider.mjs

این ارائه‌دهنده فقط برای آزمون ترتیبی محلی است. آخرین محتوای پیام را که شامل متن تاریخچه است به مدل می‌دهد و سقف ۳۲ توکن دارد. مدل و باینری داخل ZIP نیستند. در همان محیط متغیرهای سرور، برای آزمون زنده با Chromium نصب‌شده در /usr/bin/chromium و حساب‌های آزمایشی اجرا کنید.

    python -m pip install requests==2.32.5 playwright==1.62.0
    python Omega-Gateway/ai/smoke.py
    python Omega-Gateway/ai/browser_live.py
    (cd OmegaIota && python -m unittest test_iota)
    (cd OmegaPhi && python -m unittest test_phi)
    (cd rpcnode.ir && python test_chat.py)

برای Compose در Omega-Gateway/ai فایل env.example را به .env خصوصی کپی و رمزها را جایگزین کنید. نشانی ارائه‌دهنده باید از کانتینر قابل دسترس باشد. سرویس مدل روی loopback میزبان از bridge در دسترس نیست. docker compose up --build را اجرا کنید. فقط اعتبارسنجی docker compose config انجام شده است.

## قرارداد و نگهداری

GET /api/me هویت، مدل‌های مجاز و سهمیه را می‌دهد. GET و POST روی /api/chats برای لیست و ساخت هستند. GET روی /api/chats/{id} تاریخچه، PATCH با title و category و archived برای تغییر و DELETE برای حذف است. POST با text و model متن UTF-8 را به صورت بخش‌های CLI می‌دهد. برای تکرار همان درخواست هدر Idempotency-Key ثابت ۸ تا ۸۰ حرف انگلیسی، عدد، خط تیره یا زیرخط بفرستید. تکرار رد می‌شود. رابط خودکار درخواست را تکرار نمی‌کند. قطع نمایش تضمین توقف محاسبه نیست.

نسخه تک‌پردازشی است. ابتدا سرور و صادرکننده مالی را متوقف کنید. هر دو فایل SQLite یا کل volume به نام state را همراه نسخه کد و شناسه تنظیمات در محل رمزگذاری‌شده کپی کنید. برای بازیابی هر دو را با هم در محیط خالی بازگردانید، PRAGMA integrity_check و آزمون دو حساب را اجرا کنید. جدول‌ها هنگام راه‌اندازی ایجاد می‌شوند. مهاجرت تاریخچه محلی قدیمی انجام نمی‌شود. برای ارتقا نسخه‌های جدید را در شاخه مستقل تثبیت و تست کنید. برای بازگشت، کد و snapshot هم‌زمان را بازیابی و رخدادهای صادرشده را با شناسه درخواست تطبیق دهید. pending با stats مشخص در شروع بازپخش می‌شود. رزرو held بدون نتیجه قطعی پس از crash نیازمند بررسی دستی است.

## وضعیت پذیرش

- واقعی محلی، Basic دو حساب، دو گفتگو برای هر حساب، مدل SmolLM2 با OpenCode، منع مدل غیرمجاز، رد خواندن و حذف متقابل، سهمیه و منع تکرار، دسترسی و منع دسترسی API مدیر، Chromium از پیشخوان به صفحه کامل و Refresh. یک رخداد آزمایش دارای ۱۱۰ توکن ورودی و ۳۲ خروجی و هزینه گزارش‌شده صفر بود. کیفیت پاسخ ارزیابی نشد.
- شبیه‌سازی، Keycloak و OpenFGA و ارسال OpenMeter، ارائه‌دهنده در آزمون مستقل موتور، داده‌های پنل، تغییر زبان و تم در عرض ۳۷۵ و ۱۲۸۰ با API ساختگی.
- آماده انتشار عمومی نیست. ابزارها مسدودند. sandbox مستقل هر کاربر، پیوست و آزمون فایل، حافظه مستقل، مصنوعات، Markdown کامل، پخش توکنی، مدیریت نوشتنی، Google SSO، کیف پول، تعرفه و اشتراک و صورتحساب واقعی، RPC و MCP و سرور آزمایشی امگا تأیید نشده‌اند. ارتباط مالی محلی بر حسب درخواست است. جداسازی پوشه و کنترل مالکیت جایگزین جداسازی سیستم‌عامل نیست. Basic فقط روی loopback استفاده شود.

## OmegaLab phase03 HTTPS demo

The new /lab/phase03/ prefix on the Omega R&D edge uses phase03-location.conf. It forwards to a loopback-only Gateway with LAB_PRIVATE=1 and PORT=18436. Browser Basic authentication runs over HTTPS and covers every resource. Lab cookies are stripped before forwarding. Use distinct random IOTA_USERS credentials and no admin grant. Never publish the environment file. The shared review account has common chat history. Use a private browser window and close it to end Basic authentication.

On omega-chain the user services omega03-web and omega03-model run from ~/omega-rnd/phase03-demo. The run/ snapshot holds server.py, engine.py, iota.py, phi.py, lab-provider.mjs, admin.html and rpcnode.ir/. The model runs on loopback with LAB_MODEL_PORT=18435. Keep node_modules and the verified model.gguf in the working directory. Configure OMEGA_MODEL_URL with that port and /v1. State, credentials and model files stay outside the static tree. Inspect with systemctl --user status omega03-web omega03-model. To withdraw only the demo remove the two added locations, test and reload the R&D edge, then stop these two units.

Verified HTTP 401 anonymously, authenticated chat creation and response, 404 for cross-account history, and usage increment from 2 to 3 with 97 units left. Mobile Chromium recovered the answer about Rome and the same balance on reload. This is the sequential SmolLM2 provider limited to 32 generated tokens. No live identity or billing integration.

## Current identity and finance release (supersedes Basic access above)

The live lab now uses OMEGA_WEB=1, OMEGA_LOOPBACK=1 and the private Iota environment. No inbound Basic credentials. The gateway signs in through Keycloak, checks OpenFGA and serves an opaque HttpOnly Secure cookie scoped to /lab/phase03/. The proxy forwards only the demo cookie. Sessions last up to 870 seconds, survive page reloads and end on Gateway restart. The session list covers Gateway sessions only. API mutations require the configured HTTPS origin or same-origin fetch metadata plus a custom header when Origin is absent. Keep accounts.py and login.html next to server.py.

Existing test histories and the unexported ledger were backed up and mapped to Keycloak subjects before first export. Do not repeat this migration. Live replay test with exactly two dedicated users in OMEGA_TEST_USERS (private JSON mapping) runs via python3 ai/test_lab_live.py and consumes one trial unit per account. The local SmolLM2 135M Q4_K_M provider is sequential with a 2048-token context and a 32-token generation limit. Output can truncate. Quality and concurrent inference are unverified.
