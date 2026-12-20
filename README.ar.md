<div dir="rtl">

<div align="center">

<img src="assets/banner.svg" alt="Vanish — منظف رسائل ديسكورد" width="100%" />

<br/><br/>

# Vanish

**نظّف رسائلك الخاصة ومجموعات ديسكورد خلال دقائق — سريع، خاص، وبدون أي إضافات.**

[![Release](https://img.shields.io/github/v/release/maycalmrdem-star/vanish?style=for-the-badge&color=8b5cf6&label=%D8%A7%D9%84%D8%A5%D8%B5%D8%AF%D8%A7%D8%B1)](https://github.com/maycalmrdem-star/vanish/releases/latest)
[![Python](https://img.shields.io/badge/Python-3.8%2B-8b5cf6?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/downloads/)
[![Dependencies](https://img.shields.io/badge/%D8%A7%D9%84%D8%A5%D8%B6%D8%A7%D9%81%D8%A7%D8%AA-%D9%84%D8%A7%20%D9%8A%D9%88%D8%AC%D8%AF-22c55e?style=for-the-badge)](#%D8%A7%D9%84%D8%AE%D8%B5%D9%88%D8%B5%D9%8A%D8%A9-%D8%A7%D9%84%D8%A3%D8%AF%D8%A7%D8%A9-%D8%AA%D8%B9%D9%85%D9%84-%D8%B9%D9%84%D9%89-%D8%AC%D9%87%D8%A7%D8%B2%D9%83-%D9%81%D9%82%D8%B7)
[![License](https://img.shields.io/badge/License-MIT-8b5cf6?style=for-the-badge)](LICENSE)

[**تحميل v1.0.0**](https://github.com/maycalmrdem-star/vanish/releases/latest) · [**التشغيل السريع**](#%D8%A7%D9%84%D8%AA%D8%B4%D8%BA%D9%8A%D9%84-%D8%A7%D9%84%D8%B3%D8%B1%D9%8A%D8%B9) · [**الخصوصية**](#%D8%A7%D9%84%D8%AE%D8%B5%D9%88%D8%B5%D9%8A%D8%A9-%D8%A7%D9%84%D8%A3%D8%AF%D8%A7%D8%A9-%D8%AA%D8%B9%D9%85%D9%84-%D8%B9%D9%84%D9%89-%D8%AC%D9%87%D8%A7%D8%B2%D9%83-%D9%81%D9%82%D8%B7) · [**English**](README.md)

</div>

---

<div align="center">
  <img src="assets/preview.svg" alt="معاينة واجهة Vanish" width="880" />
</div>

<br/>

> **لمستخدمي ويندوز:** بعد فك الضغط، انقر مرتين على **`start.bat`** فقط. هذا هو الملف الوحيد الذي تحتاج فتحه.

---

## المميزات

| | الميزة | التفاصيل |
|---|---|---|
| **1** | **ثلاث خطوات فقط** | الصق التوكن، اختر المحادثة، ثم اكتب `DELETE` للتأكيد. |
| **2** | **اختيار مرن للمحادثة** | عبر رقم المحادثة (Channel ID)، أو رابطها، أو اسم المستخدم، أو من قائمة `list`. |
| **3** | **فحص قبل الحذف** | يعرض عدد رسائلك، ورسائل المكالمات، ورسائل الطرف الآخر قبل حذف أي شيء. |
| **4** | **التزام بحدود السرعة** | يقرأ ترويسات `X-RateLimit` من ديسكورد ليعمل بأقصى سرعة مسموحة بأمان. |
| **5** | **إعادة محاولة تلقائية** | يعيد محاولة الأخطاء المؤقتة تلقائياً ويسجّل أرقام الرسائل ورموز الأخطاء فقط. |
| **6** | **فلاتر ووضع تجربة** | فلترة بالتاريخ أو النص، ووضع `--dry-run` للمعاينة بدون حذف. |
| **7** | **بدون أي إضافات** | ملف بايثون واحد مقروء ([`vanish.py`](vanish.py)) يعتمد على المكتبة القياسية فقط. |

---

## التشغيل السريع

### المتطلبات
- **بايثون 3.8 أو أحدث** من [python.org/downloads](https://www.python.org/downloads/) — في ويندوز فعّل خيار **"Add python.exe to PATH"** أثناء التثبيت.

### البدء
- **ويندوز:** انقر مرتين على **`start.bat`**.
- **ماك ولينكس:**
  ```bash
  python3 vanish.py
  ```

اتبع الخطوات على الشاشة:
1. **الصق التوكن** (يبقى مخفياً أثناء اللصق).
2. **اختر المحادثة** (رقم المحادثة، الرابط، اسم المستخدم، أو `list`).
3. **اكتب `DELETE`** للتأكيد. يمكنك الإيقاف في أي لحظة بالضغط على `Ctrl+C`.

---

<details>
<summary><strong>طريقة الحصول على التوكن</strong> (اضغط للفتح)</summary>

> التوكن مثل كلمة المرور: من يحصل عليه يتحكم بحسابك. لا تشاركه مع أحد ولا تلصقه إلا في Vanish.

1. افتح [discord.com/app](https://discord.com/app) في المتصفح وسجّل الدخول.
2. اضغط `F12` وافتح تبويب **Network**.
3. افتح أي محادثة، ثم اختر أي طلب إلى `api/v9`.
4. من **Request Headers** انسخ قيمة `authorization`.

*إذا شككت بتسرّب التوكن، غيّر كلمة مرور ديسكورد فوراً لإبطال جميع الجلسات.*

</details>

<details>
<summary><strong>طريقة الحصول على رقم المحادثة</strong> (اضغط للفتح)</summary>

- **الأسهل:** افتح المحادثة في المتصفح. آخر رقم في الرابط هو رقم المحادثة، أو الصق الرابط كاملاً.
- **من التطبيق:** فعّل *Settings ← Advanced ← Developer Mode*، ثم اضغط بالزر الأيمن على المحادثة واختر **Copy Channel ID**.

</details>

---

## الخصوصية: الأداة تعمل على جهازك فقط

- يعمل Vanish بالكامل على جهازك.
- يتصل فقط بخوادم ديسكورد الرسمية (`discord.com`) بدون أي تتبّع أو إحصائيات.
- التوكن يبقى في الذاكرة أثناء التشغيل فقط ولا يُحفظ في أي ملف.
- الكود كله في ملف واحد مقروء: [`vanish.py`](vanish.py).

---

## أسئلة شائعة

<details>
<summary><strong>لماذا بقيت بعض الرسائل؟</strong></summary>

ديسكورد يسمح بحذف رسائلك أنت فقط. رسائل الطرف الآخر ورسائل المكالمات لا يمكن حذفها. الفحص يعرض عدد كل نوع مسبقاً.

</details>

<details>
<summary><strong>ما سرعته؟</strong></summary>

حوالي **40 إلى 60 رسالة في الدقيقة**، وهو الحد الذي يضعه ديسكورد لكل محادثة.

</details>

<details>
<summary><strong>هل يمكن إيقافه في المنتصف؟</strong></summary>

نعم، اضغط `Ctrl+C`. ما حُذف يبقى محذوفاً، والتشغيلة التالية تكمل الباقي.

</details>

---

## الملفات

| الملف | ما هو |
|---|---|
| `start.bat` | **انقر عليه مرتين لتشغيل الأداة** |
| [`vanish.py`](vanish.py) | الأداة نفسها |
| [`HOW-TO-USE.txt`](HOW-TO-USE.txt) | تعليمات مختصرة بالعربية والإنجليزية |
| [`README.md`](README.md) / [`README.ar.md`](README.ar.md) | هذا الشرح |
| [`CHANGELOG.md`](CHANGELOG.md) | سجل الإصدارات |
| [`LICENSE`](LICENSE) | رخصة MIT |

---

## تواصل وإخلاء مسؤولية

- **ديسكورد:** `rru.1` · **إنستغرام:** [@riyad__31mh](https://www.instagram.com/riyad__31mh/)

> Vanish غير تابع لشركة Discord ولا معتمد منها. أتمتة حساب المستخدم (self-bot) مخالفة [لشروط ديسكورد](https://discord.com/terms) وقد تؤدي إلى إيقاف الحساب. استخدامك للأداة على مسؤوليتك، والرسائل المحذوفة لا يمكن استرجاعها.

<div align="center">
  <sub>مرخّص تحت <a href="LICENSE">رخصة MIT</a></sub>
</div>

</div>
