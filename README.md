# regex-tester-offline — test regex locally, never paste private text into a website

**Find every regex match, its groups and a replace preview — 100% offline, no dependencies, EN/AR.**
**اعرف كل مطابقة لتعبيرك النمطي ومجموعاتها ومعاينة الاستبدال — أوفلاين بالكامل ومن غير مكتبات، بالعربي والإنجليزي.**

## Try it | جرّبها

```bash
python3 regex_tester.py '\d{4}-\d{2}-\d{2}' 'deadline 2026-12-22, backup 2027-01-05'
# 2 match(es) | مطابقة
# [1] '2026-12-22' at 9:19
# [2] '2027-01-05' at 28:38

# Named groups + replace preview | مجموعات مسماة + معاينة استبدال
python3 regex_tester.py '(?P<y>\d{4})-(?P<m>\d{2})-(?P<d>\d{2})' '2026-12-22' --replace '\g<d>/\g<m>/\g<y>'
# replace preview (1 replacement(s)) | معاينة الاستبدال:
# 22/12/2026

# Flags, files, stdin and JSON | الأعلام والملفات والإدخال وJSON
python3 regex_tester.py '^error' --file app.log --flags im
cat notes.txt | python3 regex_tester.py '\w+@\w+\.\w+' --json
```

Exit codes: `0` = matches found, `1` = no match, `2` = bad pattern/flags/input — so it drops straight into scripts and CI checks.

## Why offline? | ليه أوفلاين؟

Online regex testers ask you to paste your text — logs, emails, tokens — into someone else's website. This tool never leaves your machine: no network, no dependencies, just Python 3.10+ standard library.
مواقع اختبار الـRegex بتطلب تلصق نصك — لوجات أو إيميلات أو توكنات — عند حد تاني. الأداة دي ما بتخرجش من جهازك: من غير شبكة ومن غير مكتبات، بايثون بس.

> ⚠️ A badly written pattern can be very slow on long text (catastrophic backtracking). Input is capped at 1,000,000 characters; test suspicious patterns on a small sample first.

## Tests | الاختبارات

```bash
python3 -m pytest tests/ -q
```

## Transparency | الشفافية

Built with AI assistance and published under Mohamed's (Dark Soul) supervision and review — not hand-written by him, and never claimed otherwise.
اتعملت بمساعدة الذكاء الاصطناعي واتنشرت تحت إشراف محمد (Dark Soul) ومراجعته — مش مكتوبة بإيده ومش بندّعي غير كده.

MIT License. ⭐ If it helped you, a star helps other learners find it.
