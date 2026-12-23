# EE202 Final Exam Study App

A study app for EE202 (Python and object-oriented programming) that runs on your own computer. It has lessons, a code editor that runs real Python, and questions and exercises that grade themselves.

The lessons and buttons are in Arabic. The questions and code are in English, like the exam.

| Part | What you get |
|---|---|
| Lessons | 74 lessons: midterm review, Lists, Classes, Inheritance, Files and Exceptions |
| Questions | 185 questions with an explanation for every answer, including a timed 40-question mock final |
| Coding exercises | 24 auto-graded exercises, including a full practical exam |
| Step by step | Watch the variables change as each line runs |

## Run it on Windows

**1. Install Python (once)**

Download it from [python.org/downloads](https://www.python.org/downloads/). On the first installer screen, **check `Add python.exe to PATH`**, then click Install. Skip this step if you already have Python.

**2. Download the app**

At the top of this page, click the green **Code** button, then **Download ZIP**.

**3. Extract it**

Right-click the ZIP and choose **Extract All**. The app will not run from inside the ZIP.

**4. Start it**

Double-click `EE202.bat`. The app opens in its own window.

If you see **Windows protected your PC**, that is the usual warning for scripts downloaded from the internet. All the code is here for you to read first. To continue, click **More info**, then **Run anyway**.

## Run it on Mac or Linux

This has not been tested on Mac or Linux, but it should work. Open a terminal in the app folder and run:

```bash
python3 app.py
```

It opens in your browser. Keep the terminal open while you study, and press `Ctrl+C` when you finish.

## How to study with it

1. Read a lesson and predict the example's output before you click **تشغيل** (Run).
2. Not sure why you got that output? Click **خطوة بخطوة** (Step by step).
3. Answer the chapter's questions, then do its coding exercises.
4. Review the **أغلاطي** (My mistakes) page.
5. Save the mock final for last.

Your progress is saved automatically on your computer in `progress.json`. To start over, close the app and delete that file.

## Troubleshooting

| Problem | Fix |
|---|---|
| A black window says Python is not installed | Reinstall Python and check `Add python.exe to PATH` |
| Nothing happens after double-clicking | Make sure you extracted the ZIP. Then open a terminal in the folder and run `python app.py` to see the error |
| Your code is stopped after 8 seconds | It probably has an infinite loop |
| You downloaded a newer version and want your old progress | Copy `progress.json` from the old folder to the new one |

## Notes

- The questions are written around the course topics. They are **not a copy of any exam**, and they do not replace the slides.
- Answers to the output questions were checked by running the code. Found a mistake? Open an **Issue** on this page.
- The app runs whatever code you type, with your own user permissions. Do not paste code you do not trust.
