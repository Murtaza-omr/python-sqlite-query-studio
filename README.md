# استوديو استعلامات SQLite ببايثون | Python SQLite Query Studio

**المبرمج مرتضى / Programmer Mortada**

🔗 **المعاينة الحية / Live preview:** https://murtaza-omr.github.io/python-sqlite-query-studio/

## العربية

محرك استعلامات علائقية **حقيقي** يعمل بالكامل في المتصفح على بياناتك — مثل أدوات DB Fiddle وSQLiteOnline المنتشرة في أمريكا وأوروبا، لكن بالعربي والإنجليزي. استورد جداول CSV أو JSON، واكتب SQL حقيقياً يُنفَّذ فعلاً بمحرك مكتوب بجافاسكربت، مع لوحة تحكم حية بمؤشرات محسوبة من بياناتك الفعلية ورسم بياني وسجل أحداث، ومساعد «صابونة AI» داخل الصفحة. بياناتك تبقى على جهازك ولا تُرسل لأي خادم.

### ما يدعمه المحرك فعلياً
- `SELECT` مع أعمدة و`*` و`DISTINCT` وأسماء مستعارة `AS` وتعبيرات حسابية `+ - * / %` وربط نصي `||`
- `FROM` مع `INNER JOIN` و`LEFT JOIN` و`CROSS JOIN` و`ON`
- `WHERE`: مقارنات `= != <> < <= > >=`، و`AND/OR/NOT` مع أقواس، و`LIKE` مع `ESCAPE`، و`IN (...)`، و`BETWEEN`، و`IS [NOT] NULL`، و`CASE WHEN/ELSE/END`
- `GROUP BY` و`HAVING` ودوال تجميع `COUNT(*)/COUNT(col)/SUM/AVG/MIN/MAX`
- `ORDER BY` متعدد `ASC/DESC` و`LIMIT/OFFSET`
- دوال `UPPER LOWER LENGTH ABS ROUND COALESCE TRIM`
- استيراد CSV مقتبس (RFC 4180) وJSON (مصفوفة كائنات) مع استنتاج أنواع الأعمدة، وتصدير النتيجة CSV/JSON
- خطة تنفيذ مبسطة صادقة بعدد صفوف حقيقي لكل مرحلة، وسجل استعلامات بالزمن وعدد الصفوف
- أخطاء SQL برسائل واضحة ثنائية اللغة مع موضع الخطأ

### حدود صريحة
المتصفح للقراءة فقط: لا `INSERT/UPDATE/DELETE`، لا استعلامات فرعية، لا `UNION`/`WITH`، لا دوال نوافذ، لا `RIGHT/FULL JOIN`. الجداول `customers` و`orders` عيّنة اصطناعية موسومة بوضوح للتجربة وليست بيانات حقيقية. لقواعد SQLite حقيقية (`.db`) استخدم ملف بايثون المرافق.

### طريقة الاستخدام خطوة بخطوة
1. افتح رابط المعاينة — ستجد العيّنة التجريبية محمّلة وموسومة ببانر واضح.
2. اضغط أي مثال جاهز (ربط، تجميع، تصفية…) لتنفيذه فعلاً، أو اكتب استعلامك في المحرر.
3. نفّذ بزر «تنفيذ الاستعلام» أو `Ctrl+Enter`، وراجع خطة التنفيذ وجدول النتائج.
4. لبياناتك الحقيقية: اكتب اسم جدول، اختر ملف CSV/JSON أو الصق المحتوى، واضغط «استيراد كجدول».
5. صدّر أي نتيجة بزرّي تصدير CSV/JSON، وراجع لوحة التحكم في الصدارة لمؤشراتك الحية.
6. اسأل صابونة AI (الكرة الحمراء) عن جداولك أو كيف تكتب JOIN وGROUP BY.
7. بدّل اللغة عربي/إنجليزي من الزر أعلى الصفحة.

### ملف بايثون الحقيقي `sqlite_studio.py`
بالمكتبة القياسية فقط (`sqlite3`)، يعمل على قواعد `.db` حقيقية:

```bash
python3 sqlite_studio.py demo --db sample.db
python3 sqlite_studio.py import data.csv --db app.db --table my_table
python3 sqlite_studio.py import data.json --db app.db --table people
python3 sqlite_studio.py query "SELECT city, COUNT(*) FROM customers GROUP BY city" --db sample.db --csv out.csv
python3 sqlite_studio.py schema --db sample.db
```

---

## English

A **real** relational query engine running entirely in your browser on your data — like the DB Fiddle / SQLiteOnline tools common in the US and Europe, in Arabic and English. Import CSV or JSON tables and write real SQL that actually executes in a JavaScript engine, with a live dashboard of indicators computed from your actual data, a chart, an event log, and the Sabouna AI assistant inside the page. Your data stays on your device and is never sent to a server.

### What the engine actually supports
- `SELECT` with columns, `*`, `DISTINCT`, `AS` aliases, arithmetic `+ - * / %` and `||` concatenation
- `FROM` with `INNER JOIN`, `LEFT JOIN`, `CROSS JOIN` and `ON`
- `WHERE`: comparisons `= != <> < <= > >=`, `AND/OR/NOT` with parentheses, `LIKE` with `ESCAPE`, `IN (...)`, `BETWEEN`, `IS [NOT] NULL`, `CASE WHEN/ELSE/END`
- `GROUP BY`, `HAVING`, aggregates `COUNT(*)/COUNT(col)/SUM/AVG/MIN/MAX`
- Multi-key `ORDER BY ASC/DESC`, `LIMIT/OFFSET`
- Scalar functions `UPPER LOWER LENGTH ABS ROUND COALESCE TRIM`
- Quoted CSV import (RFC 4180) and JSON (array of objects) with column type inference; result export to CSV/JSON
- An honest simplified execution plan with real row counts per stage, and query history with time and row counts
- Clear bilingual SQL error messages with error position

### Honest limits
The browser is read-only: no `INSERT/UPDATE/DELETE`, no subqueries, no `UNION`/`WITH`, no window functions, no `RIGHT/FULL JOIN`. The `customers`/`orders` tables are a clearly banner-tagged synthetic sample, not real data. For real SQLite database files (`.db`) use the companion Python file.

### How to use, step by step
1. Open the live preview — the demo sample is loaded and clearly banner-tagged.
2. Click any ready example (join, grouping, filtering…) to actually run it, or write your own query in the editor.
3. Run with the Run button or `Ctrl+Enter`, then review the execution plan and result table.
4. For your real data: type a table name, choose a CSV/JSON file or paste the content, press “Import as table”.
5. Export any result with the CSV/JSON buttons and watch your live indicators on the dashboard up top.
6. Ask Sabouna AI (the red ball) about your tables or how to write JOIN and GROUP BY.
7. Switch Arabic/English with the button at the top.

### The real Python file `sqlite_studio.py`
Standard library only (`sqlite3`), works on real `.db` databases:

```bash
python3 sqlite_studio.py demo --db sample.db
python3 sqlite_studio.py import data.csv --db app.db --table my_table
python3 sqlite_studio.py import data.json --db app.db --table people
python3 sqlite_studio.py query "SELECT city, COUNT(*) FROM customers GROUP BY city" --db sample.db --csv out.csv
python3 sqlite_studio.py schema --db sample.db
```

---

**المبرمج مرتضى / Programmer Mortada**

📷 Instagram: [@hd34](https://instagram.com/hd34) · 📞 [+17633422732](tel:+17633422732) · 📞 [+447576061496](tel:+447576061496)
