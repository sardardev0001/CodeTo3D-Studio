# ادامه توسعه CodeTo3D Studio
وضعیت فعلی: نسخه توسعه 0.1.1، PARTIAL. سورس را در روت پروژه جدید باز کن. گزارش `docs/RELEASE_STATUS.md` و `docs/REQUIREMENTS_MATRIX.md` مرجع وضعیت است؛ هیچ تست مسدود را موفق فرض نکن.

ماموریت بعدی: رساندن محصول به 1.0 واقعی. ابتدا فقط audit و تست baseline، سپس رفع نقص‌ها به ترتیب زیر:
1. بررسی نصب Python/Node/Blender/Houdini بدون نصب مجدد ابزار سالم. بررسی رسمی نسخه‌ها و ایجاد lockfile معتبر، نصب وابستگی‌ها و audit.
2. اجرای تست هسته، راه‌اندازی داشبورد واقعی و Playwright در 1440/1024/768/360؛ رفع خطاها و ثبت screenshot. تست EN/FA، light/dark و accessibility.
3. Blender واقعی: اجرای bpy، Geometry Nodes و انیمیشن، متریال و UV؛ تست باز کردن خروجی‌ها و round-trip GLB/FBX/OBJ/BLEND. Houdini فقط با لایسنس موجود: بررسی HOM/VEX و ROP واقعی، در غیر این صورت BLOCKED مستقل.
4. تکمیل Next/Monaco/Three، panels، multi-file source، پارامترهای Schema، Node Editor واقعی، timeline/keyframes/rigging و native material editing. تغییرات GUI را در override layer پایدار ذخیره کن؛ fake success ممنوع.
5. تست AI محلی با مدل واقعی و vision review، approval/diff/checkpoint، توقف/timeout، MCP SDK. تکمیل ایجنت‌ها، ابزارهای محدود و permissions. بدون ارسال داده به بیرون مگر با اجازه.
6. اضافه کردن validation/LOD/export presets/asset library، SQLite index در صورت نیاز، تست امنیت اجرای کد در محیط OS-isolated. Process separation sandbox نیست.
7. build و تست Electron/NSIS/Portable روی Windows تمیز، مستندات دوزبانه، manifest و SHA256؛ تست خروجی مستقل از repo و گزارش وضعیت با شواهد. موارد unresolved را BLOCKED ثبت کن. انتشار GitHub فقط با مجوز کاربر.

اگر منابع مهندسی خصوصی به‌طور جداگانه در اختیار تو قرار گرفته‌اند، از آن‌ها برای توسعه استفاده کن؛ اما هیچ Hook/MCP/Skill شخص ثالث را بی‌بررسی نصب یا اجرا نکن. هیچ‌کدام از پروژه‌های موجود یا داده کاربر را تغییر/پاک نکن. اگر ابزار یا مجوز موجود نیست، کارهای مستقل را ادامه بده و blocker را صریح گزارش کن.
