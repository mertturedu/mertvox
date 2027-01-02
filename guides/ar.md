<div dir="rtl">

# دليل MertVox

[English](en.md) · [Türkçe](tr.md) · [Español](es.md) · [Português](pt.md) · [Deutsch](de.md) · [Français](fr.md) · [Italiano](it.md) · [Русский](ru.md) · [العربية](ar.md) · [日本語](ja.md) · [中文](zh.md) · [Bahasa Indonesia](id.md)

يقرأ MertVox القصص القصيرة بصوت عالٍ كما يحكيها إنسان، بـ 12 لغة. كل شيء يعمل مجانًا على حاسوبك.

## ما تحتاج إليه

|  |  |
|---|---|
| الحاسوب | جهاز Mac بمعالج Apple (مجرَّب، بذاكرة 24 غيغابايت)، أو حاسوب بنظام Windows أو Linux، والأفضل ببطاقة NVIDIA (من المتوقع أن يعمل، لكنه لم يُجرَّب بعد بالصوت الحقيقي) |
| المساحة | نحو 10 غيغابايت على القرص. يُنزَّل نموذج الصوت (5.2 غيغابايت) مرة واحدة فقط |
| الحساب | حساب مجاني على Hugging Face |

## التثبيت

1. افتح الطرفية. **Mac:** اضغط ⌘ مع المسافة، واكتب <code dir="ltr">Terminal</code>، ثم اضغط Enter. **Windows:** اضغط مفتاح Windows، واكتب <code dir="ltr">PowerShell</code>، ثم اضغط Enter. **Linux:** اضغط Ctrl وAlt وT معًا.
2. انسخ إليها السطر المناسب لحاسوبك واضغط Enter:

**macOS, Linux**

</div>

```bash
curl -fsSL https://raw.githubusercontent.com/mertturedu/mertvox/main/install.sh | sh
```

<div dir="rtl">

**Windows**

</div>

```powershell
irm https://raw.githubusercontent.com/mertturedu/mertvox/main/install.ps1 | iex
```

<div dir="rtl">

يستغرق ذلك بضع دقائق. يجلب التثبيت نسخة Python الخاصة به وPyTorch المناسب لبطاقتك، ولا يحتاج إلى صلاحيات المدير. [طرق أخرى للتثبيت](../README.md#other-ways-to-install) (الصفحة بالإنجليزية).

3. افتح نافذة طرفية **جديدة** واكتب:

</div>

```bash
mertvox
```

<div dir="rtl">

## التشغيل الأول

يقودك MertVox في ثلاث خطوات، مرة واحدة فقط:

1. **سجّل الدخول** إلى Hugging Face من متصفحك. الحساب مجاني.
2. **اقبل الشروط** في الصفحة التي تُفتح: اضغط "Agree and access repository".
3. **نزّل** نموذج الصوت. يعرض الشريط ما تبقّى. يمكنك التوقف بـ Ctrl-C، ويتابع <code dir="ltr">mertvox setup</code> لاحقًا.

![بداية MertVox في الطرفية](../docs/studio-start.png)

## الاستوديو

اكتب نصًا واضغط Enter. يقرؤه MertVox ثلاث مرات ويشغّل القراءة الأولى. كل قراءة تختلف عن الأخرى: استمع واحتفظ بالأفضل. يعرض شريطٌ تقدّم كل قراءة. ثم تظهر كل قراءة موجةً صوتية مع مدتها، وترى الوقفات فيها.

![ثلاث قراءات مع تقدّمها وموجاتها الصوتية](../docs/studio-reading.png)

| المفتاح | ماذا يفعل |
|---|---|
| <code dir="ltr">/</code> | يفتح قائمة الأوامر: اختر بـ ↑ ↓ وEnter |
| <code dir="ltr">↑</code> | يعيد نصًا سابقًا |
| <code dir="ltr">Space</code> | يُسمعك الصوت المحدد في قائمة <code dir="ltr">/voice</code> |
| <code dir="ltr">Ctrl-C</code> | يوقف القراءة؛ مرتين: يغلق الاستوديو |

تبدأ الأوامر بالعلامة <code dir="ltr">/</code>:

| الأمر | ماذا يفعل |
|---|---|
| <code dir="ltr">/help</code> | يعرض كل الأوامر |
| <code dir="ltr">/lang</code> | يختار اللغة: <code dir="ltr">/lang es</code> |
| <code dir="ltr">/voice</code> | يعرض الأصوات ويختار واحدًا منها: <code dir="ltr">/voice 2</code> أو <code dir="ltr">/voice joy</code> |
| <code dir="ltr">/hear</code> | يُسمعك الصوت قبل استخدامه: <code dir="ltr">/hear joy</code> |
| <code dir="ltr">/takes</code> | يحدد عدد القراءات: <code dir="ltr">/takes 6</code> |
| <code dir="ltr">/again</code> | يقرأ آخر نص من جديد وينشئ قراءات جديدة |
| <code dir="ltr">/play</code> | يشغّل قراءة: <code dir="ltr">/play 2</code> |
| <code dir="ltr">/stop</code> | يوقف الصوت |
| <code dir="ltr">/open</code> | يفتح المجلد الذي فيه ملفات wav |
| <code dir="ltr">/file</code> | يقرأ ملفًا نصيًا: <code dir="ltr">/file story.txt</code> |
| <code dir="ltr">/set</code> | يعرض كل الإعدادات ويغيّرها |
| <code dir="ltr">/setup</code> | يجلب نموذج الصوت: الدخول والشروط والتنزيل |
| <code dir="ltr">/clear</code> | يمسح الشاشة |
| <code dir="ltr">/quit</code> | يغلق الاستوديو |

## الأصوات

| الصوت | الأسلوب |
|---|---|
| <code dir="ltr">narrator</code> | بالتركية، راوٍ حزين وقريب |
| <code dir="ltr">chat</code> | بالتركية، هادئ كالحديث مع صديق |
| <code dir="ltr">joy</code> | بالتركية، مرح |
| <code dir="ltr">varen</code> | بالتركية، صوت رجل عميق وواضح |
| <code dir="ltr">orvan</code> | بالتركية، صوت رجل نقي ومتوازن |
| <code dir="ltr">savrin</code> | بالتركية، صوت رجل دافئ وحيوي |
| <code dir="ltr">zelya</code> | الإنجليزية، صوت امرأة شابة، مشرق وسريع |
| <code dir="ltr">nerisa</code> | الإنجليزية، صوت امرأة هادئ وواضح |
| <code dir="ltr">velmira</code> | الإنجليزية، صوت امرأة متزن بلكنة بريطانية |
| <code dir="ltr">corvan</code> | الإنجليزية، صوت رجل عميق وثابت |
| <code dir="ltr">kaelor</code> | الإنجليزية، صوت رجل ناعم ودافئ |
| <code dir="ltr">en</code> <code dir="ltr">es</code> <code dir="ltr">pt</code> <code dir="ltr">de</code> <code dir="ltr">fr</code> <code dir="ltr">it</code> <code dir="ltr">ru</code> <code dir="ltr">ar</code> <code dir="ltr">ja</code> <code dir="ltr">zh</code> <code dir="ltr">id</code> | أسلوب كلام قارئ لغته الأم هي هذه اللغة؛ يُختار تلقائيًا بحسب اللغة |
| <code dir="ltr">en-sad</code> <code dir="ltr">es-sad</code> <code dir="ltr">pt-sad</code> <code dir="ltr">de-sad</code> <code dir="ltr">fr-sad</code> <code dir="ltr">it-sad</code> <code dir="ltr">ru-sad</code> <code dir="ltr">ar-sad</code> <code dir="ltr">ja-sad</code> <code dir="ltr">zh-sad</code> <code dir="ltr">id-sad</code> | حزين، للقصص الهادئة؛ جديد وما زال مكتومًا قليلًا |
| <code dir="ltr">donor</code> | تسجيل إنجليزي بسيط، يُستخدم لكل اللغات الأخرى |

يمكنك أيضًا استخدام تسجيل نقي مدته من 5 إلى 15 ثانية: <code dir="ltr">/voice my-recording.wav</code>. استخدم فقط الأصوات التي لديك إذن باستخدامها.

## من دون الاستوديو

أمر واحد يجري القراءات نفسها، مثلًا من برامجك الخاصة:

</div>

```bash
mertvox say "سنخرج غدًا في الصباح الباكر، والطقس جميل." --lang ar --takes 3
```

<div dir="rtl">

توجد ملفات wav في المجلد <code dir="ltr">output</code>.

## نصائح

- اكتب كما يتكلم الناس: جمل قصيرة وعلامات ترقيم عادية.
- اختر صوتًا يناسب شعور النص. هذا أكثر ما يغيّر النتيجة.
- أنشئ 6 قراءات للنص المهم واستبعد ما فيه وقفات غريبة.
- يمكن أن يصل النص إلى 600 حرف، أو 300 حرف بالعربية واليابانية والصينية. قسّم النصوص الأطول عند نهاية فقرة.

## إذا حدث خطأ

| الرسالة | ما العمل |
|---|---|
| <code dir="ltr">ACCESS NEEDED</code> | اكتب <code dir="ltr">/setup</code> في الاستوديو أو نفّذ <code dir="ltr">mertvox setup</code>. |
| <code dir="ltr">NO CONNECTION</code> | تحقق من الاتصال بالإنترنت وحاول مرة أخرى. التنزيل المتوقف يُستأنف. |
| <code dir="ltr">out of memory</code> | أغلق البرامج الكبيرة الأخرى وحاول مرة أخرى. |
| <code dir="ltr">command not found: mertvox</code> | افتح نافذة طرفية جديدة. وإن لم يُفد ذلك، فشغّل سطر التثبيت مرة أخرى. |
| <code dir="ltr">the end may be broken</code> | هذه القراءة أطول بكثير من غيرها. أنشئ قراءات جديدة بالأمر <code dir="ltr">/again</code>. |
| أي شيء آخر | نفّذ <code dir="ltr">mertvox doctor</code>: يجد المشكلة ويقول كيف تُحل. |

## التحديث والإزالة

للتحديث، شغّل سطر التثبيت مرة أخرى. ولإزالة MertVox:

</div>

```bash
uv tool uninstall mertvox
```

<div dir="rtl">

نموذج الصوت موجود في المجلد <code dir="ltr">~/.cache/huggingface</code>. احذف المجلد <code dir="ltr">models--mertturedu--mertvox</code> داخل <code dir="ltr">hub</code> لاستعادة المساحة.

## من المفيد أن تعرف

تختلف الجودة من قراءة إلى أخرى، وهي ليست بمستوى أفضل الأصوات التجارية. قيّم الأصوات التركية مستمع واحد. ولم يقيّم اللغات الأخرى بعدُ أحد من الناطقين بها.

الصوت من إنتاج الذكاء الاصطناعي: أخبر مستمعيك بذلك، ولا تقلّد شخصًا حقيقيًا من دون إذن.

المصادر والترخيص: [NOTICE](../NOTICE) · [LICENSE](../LICENSE)

</div>
