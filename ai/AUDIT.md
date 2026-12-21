# تصمیم معماری و شواهد سورس

**انتخاب برای نمونه، گونه محدود A**. موتور OpenCode با یک قرارداد گفتگو برای هر دو نمای پیشخوان. نسخه وب کاربر از پیشخوان امگا می‌آید. ادغام کامل رابط بومی OpenCode هنوز انجام نشده است. در صورت نیاز به امکانات پیشرفته، ابتدا اجزای نمایشی packages/session-ui از نسخه سازگار Omega ارزیابی شوند. بارگذاری کل برنامه توسعه‌دهنده، مسیرهای مدیریت میزبان را هم وارد دامنه اعتماد مشتری می‌کند. قرارداد CLI نمونه را نباید با HTTP نسخه‌های زیر یکسان فرض کرد.

## موجودی خوانده‌شده

مبدأ ردیف‌های بدون سازمان https://github.com/OmegaShell است. هش‌ها مربوط به ممیزی‌اند و به‌تنهایی اثبات اجرای آن نسخه نیستند.

|مخزن و شاخه|commit|مجوز و مشاهده|
|---|---|---|
|Omega dev|240e109cb7b27481cb3fd5fc42e8d37ce8b155db|مرجع شاخه|
|Omega source-collection|0e8b03da2fa38d5a599ab933b65456b223ae2f2f|MIT، شامل app و session-ui|
|Omega-OpenCode dev|e747a1b094df3c1a42b12561efc0526891d58b04|MIT، بدون packages/app|
|anomalyco/opencode|415d217bc37d036d50723182dcf48aa2b53aa76a|MIT|
|OmegaHermes main|f8cafbacbe063ac761ccad858e9c5cbc988c78b0|MIT|
|NousResearch/hermes-agent|389370cbe1003618a6dbf48fff8bb5cc24d8e119|MIT|
|nesquena/hermes-webui|abf27bf75161a79637503363bc3ce1981ad80b43|MIT، پروژه مستقل|
|OmegaIota source-collection|8a68b7be7ffed863218bef412671b16b7a9afd30|گردآوری منابع|
|OmegaPhi source-collection|7ca425787d7d1bcf9ac9ff15c2b253b09074d9f2|گردآوری منابع|
|rpcnode.ir main|94161ba787d4c2e42c4fff01f8e3ea9b0f349450|پیشخوان|

در هر دو مخزن موتور، اجرای git diff --stat HEAD^^ HEAD فقط ده خط افزوده به README نشان داد. والد پیش از دو تغییر مستندات برای OpenCode برابر 405e5f2e0df655fd52a74f8e40f51ba893532bd8 و برای Hermes برابر 54a7413f1de6116312cabcdc7dadaa5a7261768f است. مقایسه درخت‌های کاری با بالادست با diff -qr --exclude=.git به ترتیب ۲۵۲۳ و ۲۸۳۰ سطر تفاوت داد. این عدد شامل دایرکتوری‌ها و اختلاف زمان نسخه است و شمار تغییرات اختصاصی امگا محسوب نمی‌شود. ادعای سرویس فعال در README در این ممیزی روی سرور تأیید نشده است.

|منبع|نسخه ثبت‌شده در sources|main بررسی‌شده|مجوز ریشه main|
|---|---|---|---|
|Omega-CraftAI|145a4f1c9c6bdee4dc08fea5b7f8396ca11940f3|5b35bfb3ef58f35cc91a39ec428d158e7ae1eba2|LICENSE-APACHE و LICENSE-MIT|
|Omega-Gateway|dc39b9e375e3f47388351516ff78123a5159043e|5b10768ffbe38f8827b9bc7d8949bdae9116f44d|MIT|
|OmegaIota-Keycloak|dcb5aa68085ecb153a4b5fd257ceade14bf21c26|b64cfa305ba4e83528ab9b34c3cda7c426299f62|Apache-2.0|
|OmegaIota-OpenFGA|aba82634ceb31e8bde33b9a07c4f176b37290e7d|5410d1d78020a0062eab1ab6edd672dd5c81472b|Apache-2.0|
|OmegaPhi-OpenMeter|f8ddcfcf781b0a316ecae8206ed67cbec92ad60a|c8ef717ad60e6110cacd1d2f07bc85dfb4b1b1cf|Apache-2.0|

sources/README و git ls-tree نشان می‌دهند گردآوری، زیرماژول‌های مستقل است. برای پنج مورد اخیر README، فهرست مسیرها و مجوز ریشه بررسی شد. در docs/guides/admin-api کی‌کلاک مستندات مدیریت و در api/spec/packages/aip/src/billing/operations.tsp قرارداد مالی OpenMeter موجود است. CraftAI از storytold/craft-ai-integrations برای Provider و MCP و Gateway از hayone1/craft-web-gateway برای پروکسی معرفی شده‌اند. در جستجوی نام مسیرهای این دو شواهد پنل مدیریت مشتری یا RJKit پیدا نشد. درباره پوشش RJKit نتیجه قطعی نداریم. OmegaLab در دسترس نبود. در refs قابل دریافت این دوازده مخزن شاخه دقیق management-structure یافت نشد. خروجی مستقل Codex قبلی در فضای کار اولیه موجود نبود.

مجوز ریشه به کل زنجیره وابستگی تعمیم ندارد. برای انتشار باید bun.lock و uv.lock و pnpm-lock.yaml مرتبط با نسخه انتخابی، باینری‌ها، افزونه‌های پویا و فونت‌ها جداگانه فهرست و NOTICE و انتساب‌ها همراه توزیع حفظ شوند. ممیزی حقوقی کامل وابستگی‌ها انجام نشده است.

## مقایسه بر اساس کد

ستون OpenCode نمای وب Omega/source-collection و هسته مخزن مستقل را تفکیک می‌کند. مسیرهای api در ستون Hermes مربوط به WebUI مستقل هستند. این جدول حاصل خواندن فایل است. نتایج اجرای نمونه در گزارش آزمون جداست.

|موضوع|OpenCode|Hermes|
|---|---|---|
|موتور و توسعه|TypeScript و Effect، core/src/session شامل prompt و execution و model-transport و packages/plugin|AIAgent در run_agent.py و agent/turn_tool_round.py و provider_registry.py پایتون|
|وب و چندگفتگو|در Omega مسیر packages/app/src/shell/navigation برای فهرست، ریشه و فرزند، archive و session-ui-provider برای نمایش|api/session_ops.py، session_lifecycle.py، route_session_list_cache.py و static با چرخه انتشار مستقل|
|تاریخچه و بازیابی|core/src/database با SQLite، session/history و revert و compaction و fork|persistence/conversation و persistence/sqlite، فشرده‌سازی agent/context_compressor و بازیابی api/session_recovery، hermes_state لایه سازگاری منسوخ|
|فایل و پیوست|server/src/handlers شامل blob، media، artifact و fs|api/upload.py و gateway/platforms/api_server_media_parts.py|
|جریان و توقف|event-feed و session.execution.interrupted|api/streaming.py با SSE و CANCEL_FLAGS|
|مدل و ابزار|model-resolver، handlerهای provider و mcp و permission|provider_registry، tool_executor، tools/mcp و api/route_approvals|
|حافظه|دستورهای پروژه، تاریخچه و فشرده‌سازی، حافظه شخصی مستقل تأیید نشد|agent/memory_manager.py و tools/memory_tool_store.py و محدوده پروفایل|
|مجوز و OIDC|SECURITY.md درباره Basic و نبود sandbox صریح است. اتصال مستقیم کاربر به Iota تأیید نشد|api/auth_oidc.py دارای discovery، بررسی state و issuer و فیلتر مقادیر مجاز است|
|چندکاربر و مدیریت مشتری|تنظیمات پروژه و Provider با مدیریت مشتری تفاوت دارد|profiles و کنترل تأیید ابزار، بدون اثبات عزل کامل مشتری|
|مصرف|handlers/usage و session.contextUsage|api_server.py شامل input_tokens، output_tokens، cache و tool_call_count است. جمع نشست را برای هر پیام دوباره صورتحساب نکنید|
|API و SDK|packages/sdk میزبان درون پردازه، packages/client شبکه و AsyncIterable|gateway/platforms/api_server.py شامل chat/completions و responses و runs و مدل‌ها، فراخوانی پایتونی AIAgent|
|ارتقا|با ثابت نگه‌داشتن CLI و آزمون خروجی JSON کم‌هزینه‌تر از پیوند مستقیم UI دو نسخه است|هماهنگی نسخه موتور، WebUI و api/agent_compat.py لازم است|

در هر دو، احراز هویت و تأیید ابزار به تنهایی عزل محیط کار را تضمین نمی‌کنند. برای سرویس مشترک، مالکیت هر نشست و فایل باید در سرور بررسی و اجرای هر مشتری با UID و volume مستقل، بدون سوکت Docker، با فایل‌سیستم پایه فقط‌خواندنی، محدودیت منابع و خروجی شبکه محدود به واسطه مدل انجام شود. جداسازی HOME به تنهایی کافی نیست.

## ارزیابی گزینه‌ها

A کامل با نسخه هماهنگ app و سرور مزیت ابزارها و نمایش تاریخچه بومی دارد ولی به پالایش دسترسی‌های میزبان نیاز دارد. گونه محدود A یک موتور و یک مسیر گفتگو دارد. B با WebUI مستقل در حافظه و OIDC آماده مزیت دارد، ولی api/streaming.py خود مسئول اجرای thread ایجنت است و باید مرز اجرا و پروفایل‌ها دوباره با Iota تطبیق داده شوند. اگر حافظه پایدار معیار اصلی شود B ارزش آزمون مستقل دارد.

C نیازمند بازسازی بخش بزرگی از سرور است. از packages/protocol/src/groups و packages/schema/src/session-event.ts در Omega قرارداد زیر به دست می‌آید.

* GET و POST روی /api/session فهرست و ایجاد را پوشش می‌دهند. POST روی /api/session/:sessionID/prompt پیش از اتمام اجرا برمی‌گردد. نیاز به نگاشت پایدار مالک، location، شناسه نشست، پیام و اجرای Hermes وجود دارد. fork و revert و archive باید با تاریخچه واقعی هماهنگ بمانند.
* GET /api/event با server.connected آغاز می‌شود. در نسخه جدید session.text.delta دارای assistantMessageID و ordinal و delta است. message.part.delta متعلق به schema/v1 است. نگاشت response.output_text.delta از api_server_openai_routes.py به تنهایی کافی نیست. پس از قطع جریان باید پیام نهایی از GET /api/session/:sessionID/message بازیابی و با شناسه تطبیق داده شود.
* POST /v1/runs و GET /v1/runs/{run_id}/events در Hermes باید به session.execution.started و succeeded یا failed یا interrupted نگاشت شوند. tool.started و tool.completed و tool.failed باید ورودی، progress، success و خطای session.tool را پوشش دهند. هر permission.asked نیازمند تطبیق requestID و بررسی مجدد مجوز قبل از تبدیل POST /api/session/:sessionID/permission/:requestID/reply به /v1/runs/{run_id}/approval است.
* shell/routes/session-ui-provider.tsx و shell/navigation/source.ts به وضعیت محلی پروژه، سلسله مراتب نشست و مدل داده SDK وابسته‌اند. بازکردن کل handlers شامل shell، pty، credential و env-secret برای رفع این وابستگی‌ها مجاز نیست.

برای C مزیت اثبات‌شده‌ای متناسب با هزینه نگهداری دو پروتکل به دست نیامد. آزمون تطبیقی سرعت یا کیفیت پاسخ سه معماری اجرا نشده است.
