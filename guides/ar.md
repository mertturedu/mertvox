<div dir="rtl">

# دليل MertVox

[English](en.md) · [Türkçe](tr.md) · [Español](es.md) · [Português](pt.md) · [Deutsch](de.md) · [Français](fr.md) · [Italiano](it.md) · [Русский](ru.md) · [العربية](ar.md) · [日本語](ja.md) · [中文](zh.md) · [Bahasa Indonesia](id.md)

يقرأ MertVox القصص القصيرة بصوت عالٍ كما يحكيها إنسان، بـ 12 لغة. كل شيء يعمل مجانًا على حاسوبك.

## ما تحتاج إليه

|  |  |
|---|---|
| الحاسوب | جهاز Mac بمعالج Apple Silicon، وقد جُرّب بذاكرة 24 غيغابايت. من المتوقع أن تعمل بطاقات NVIDIA، لكنها لم تُجرَّب بعد. |
| Python | الإصدار 3.10 أو 3.11 أو 3.12 |
| التنزيل | نحو 5.7 غيغابايت، مرة واحدة فقط |
| الحساب | حساب مجاني على Hugging Face |

## التثبيت

1. افتح [صفحة النموذج](https://huggingface.co/mertturedu/mertvox) وسجّل الدخول واقبل الشروط. تفعل ذلك مرة واحدة فقط.
2. ثم انسخ هذه الأسطر إلى الطرفية:

</div>

```bash
git clone https://github.com/mertturedu/mertvox && cd mertvox
python3.12 -m venv .venv && source .venv/bin/activate
pip install -e .
hf auth login
mertvox check
```

<div dir="rtl">

**هل تستخدم Windows أو Linux؟** استعمل [الأوامر الخاصة بنظامك](../README.md#install) (الصفحة بالإنجليزية). إذا لم يعمل شيء ما، فشغّل <code dir="ltr">mertvox doctor</code>.

الأمر <code dir="ltr">mertvox check</code> ينزّل النموذج ويجري قراءة تجريبية ويعرض <code dir="ltr">OK</code>.

في كل نافذة طرفية جديدة، ادخل إلى المجلد أولًا وفعّل البيئة:

</div>

```bash
cd mertvox && source .venv/bin/activate
```

<div dir="rtl">

## الاستوديو

افتحه بهذا الأمر:

</div>

```bash
mertvox
```

<div dir="rtl">

اكتب نصًا واضغط Enter. يقرؤه MertVox ثلاث مرات ويشغّل القراءة الأولى. كل قراءة تختلف عن الأخرى: استمع واحتفظ بالأفضل.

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
| <code dir="ltr">denvar</code> | بالتركية، صوت رجل أصغر سنًا ومشرق؛ هذه الأصوات الأربعة جديدة في الإصدار 0.6.0 |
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
| <code dir="ltr">ACCESS NEEDED</code> | اقبل الشروط في صفحة النموذج، ثم نفّذ <code dir="ltr">hf auth login</code>. |
| <code dir="ltr">NO CONNECTION</code> | تحقق من الاتصال بالإنترنت وحاول مرة أخرى. التنزيل المتوقف يُستأنف. |
| <code dir="ltr">out of memory</code> | أغلق البرامج الكبيرة الأخرى وحاول مرة أخرى. |
| <code dir="ltr">command not found: mertvox</code> | فعّل البيئة: <code dir="ltr">source .venv/bin/activate</code> |
| <code dir="ltr">the end may be broken</code> | هذه القراءة أطول بكثير من غيرها. أنشئ قراءات جديدة بالأمر <code dir="ltr">/again</code>. |

## من المفيد أن تعرف

تختلف الجودة من قراءة إلى أخرى، وهي ليست بمستوى أفضل الأصوات التجارية. قيّم الأصوات التركية مستمع واحد. ولم يقيّم اللغات الأخرى بعدُ أحد من الناطقين بها.

الصوت من إنتاج الذكاء الاصطناعي: أخبر مستمعيك بذلك، ولا تقلّد شخصًا حقيقيًا من دون إذن.

المصادر والترخيص: [NOTICE](../NOTICE) · [LICENSE](../LICENSE)

</div>
