# EE202 Final App

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/home-dark.png">
  <img src="docs/home-light.png" alt="The app's home page, showing progress for each chapter">
</picture>

Study app for the EE202 final: lessons, a Python editor, and self-grading questions, in English and Arabic.

It covers Python and object-oriented programming as taught in EE202. Everything runs on your own computer with your own Python. There is nothing to sign up for and no packages to install.

## Features

- **96 lessons:** midterm review, Lists, Classes, Inheritance, and Files and Exceptions. You can edit and run every example.
- **251 questions:** each has an explanation. 40 of them form a mock final with a 90-minute timer.
- **29 coding exercises:** your code is tested automatically. Five of them make up a practical exam.
- **Step-by-step view:** watch each variable change as the code runs.
- **Two languages:** switch between English and Arabic at any time without losing progress.
- **Saved progress:** answers, code and mistakes stay on your computer.

## Screenshots

**Step by step.** Variables that refer to the same list share a color.

![An example paused at line 5, with the current variables beside the code](docs/step-by-step.png)

| Graded exercises | Questions with explanations |
|---|---|
| ![An exercise with five passing tests and one failing test](docs/exercise.png) | ![A question showing the chosen answer, the correct answer and the reason](docs/question.png) |

<details>
<summary>Arabic version</summary>

![A lesson in Arabic, laid out from right to left](docs/arabic.png)

</details>

## Install

You need Windows and [Python 3](https://www.python.org/downloads/). When you install Python, check **Add python.exe to PATH** on the first screen.

1. [Download the app as a ZIP](https://github.com/AbuAsker/EE202-Final-App/archive/refs/heads/main.zip).
2. Right-click the ZIP and choose **Extract All**. The app does not run from inside the ZIP.

Or clone it with Git:

```bash
git clone https://github.com/AbuAsker/EE202-Final-App.git
```

## Usage

Double-click `EE202.bat`. The app opens in its own window.

If Windows shows **Windows protected your PC**, click **More info**, then **Run anyway**. Windows shows this for scripts downloaded from the internet, and you can read all of the code here first.

On macOS or Linux, run this command in the app folder. It should open the app in your browser, but it has not been tested there.

```bash
python3 app.py
```

To change the language, use the **عربي** or **English** button at the top of the menu.

## Troubleshooting

| Problem | Solution |
|---|---|
| "Python is not installed" appears | Reinstall Python and check **Add python.exe to PATH**. |
| Nothing opens | Check that you extracted the ZIP. Then run `python app.py` in the folder to see the error. |
| Your code stops after 8 seconds | It probably has an infinite loop. |
| You want to keep your progress in a newer version | Copy `progress.json` from the old folder to the new one. |
| You want to start over | Close the app and delete `progress.json`. |

## Security

The app runs the code you type with your own user permissions, so do not paste code you do not trust. It accepts connections only from your own computer.

## Contributing

Found a wrong answer or an unclear lesson? [Open an issue](https://github.com/AbuAsker/EE202-Final-App/issues). Pull requests are welcome. For a large change, open an issue first.

Lessons and questions are in `content.json` (Arabic) and `content.en.json` (English). After editing them, run `python check.py`. It runs every example, question and exercise, and confirms that the two languages match.

The questions are original practice on the course topics. They are not copied from an exam and do not replace the course slides.

## Maintainer

[@AbuAsker](https://github.com/AbuAsker)

## License

[MIT](LICENSE) © 2026 AbuAsker
