# Masader demo video: narration transcript

Video: `Masader_Demo.mp4`, 7 min 8 s, 1920×1080. The narration is an AI-generated voice (Kokoro text-to-speech, voice `af_heart`) reading the text below. It is not Mariam Alshamsi's voice. The name is spoken as "muh-SAA-der". Times are minutes:seconds in the video.

## Opening: the numbers, the problem, the vision and the idea

- **0:00** Every fifteen minutes, the world's news is updated, in more than one hundred languages. No one can read it all.
- **0:07** Knowledge workers spend about twenty percent of their working time searching for information. And fifty-eight percent of people worry about telling real from fake online.
- **0:18** So we ask an AI, and the answer comes in seconds.
- **0:21** But where did the answer come from? In a 2025 study by the European Broadcasting Union, forty-five percent of AI answers about the news had at least one significant problem. And thirty-one percent had serious problems with their sources.
- **0:38** The answer is fast, but you cannot check it.
- **0:41** Now imagine a report where you can check every sentence.
- **0:45** This is Masader. In Arabic, the name means sources.
- **0:49** It is a platform for research and reports. You give it a topic and your questions. It collects information from open sources, and writes a short report, called a brief. Every sentence shows the source it came from. If a sentence has no source, it is removed.

## Who it is for, the platform, and what you get

- **1:07** The platform is for people who need answers based on evidence. For example, researchers, business analysts, students, and policy analysts.
- **1:16** The information they need is spread over many sources. Collecting it is slow, and checking it is harder.
- **1:23** The same steps can serve many topic areas: company research, technology monitoring, economic analysis, product comparisons, and current events. This semester, one topic area was built and tested: current events, with news sources.
- **1:38** The platform collects the information, and writes the report. Each sentence has a label. Corroborated means two or more sources agree. Single source means only one source said it. Disputed means the sources disagree.
- **1:53** And each sentence links to the exact words in the article. So the reader can check it with one click.

## How it works

- **2:00** How does it work? Every question goes through eight small steps.
- **2:04** Four steps use no AI. They collect the information, remove copies, add the labels, and build the page. The other four steps use the Claude AI models. They pull out the facts, check each fact, write the sentences, and check the writing.
- **2:20** The AI writes, but it does not decide alone. Fixed rules, and a second AI model, check every sentence. If a sentence fails, it is removed.
- **2:29** The system can also recover from a crash. A stage may retry, but only the worker holding the current lease can commit its result.
- **2:38** In simple words: if a step stops, another worker repeats it, and the result is saved only once.

## One investigation (drawings, with two real findings from the recorded demo)

- **2:46** Now, follow one investigation. An analyst wants to know what the Gulf airlines announced this week.
- **2:53** The analyst asks the question. The platform collects the sources, checks every statement, and writes the brief.
- **3:00** Then the analyst goes deeper. One click on a sentence shows the exact words behind it. Let us watch it happen.

## Live demo (screen recording of the real system, topic area: current events)

- **3:08** Now, the real system, on current events. A screen recording, with real AI models and live news. No part is simulated.
- **3:17** First, the system collects today's headlines, from eighteen news feeds and a news search. Two requests are refused, and the log shows this. Nine hundred and fifty-one new items are saved.
- **3:31** Next, the analyst types a topic and a question. Before any work starts, the system asks about anything unclear. Which Etihad do you mean, the airline or the railway?
- **3:44** Then the eight steps run. Eighteen seconds later, the brief is ready. The cost is about seven cents.
- **3:52** At the top, a notice says that no person has reviewed this brief yet. Below it are two findings, each with a reference number.
- **4:01** Only a reviewer can publish a brief. The analyst tries, and the system says no. With the reviewer's key, the brief becomes a public page.
- **4:13** Now, the investigation. Choose a sentence, and click its reference number.
- **4:19** Here are the publisher, the date, and the exact words that support the sentence. The label says: single source, low reliability. Fixed rules set this label, not the AI.
- **4:32** One more click opens the original article. And the method section lists every AI model and version that was used.
- **4:42** The system is also careful. When the evidence is weak, it does not guess. This oil brief was held for a person to review. And this request found nothing it could support, so the brief says so.
- **4:56** Last, a crash test. While a request is running, we stop the worker in the middle of a step.
- **5:04** The step still says running, but its time limit is counting down. When the time ends, a new worker takes over the step. This is attempt two.
- **5:14** The request finishes, and the result is saved once, not twice.

## Results, and what comes next

- **5:27** So, how well does it work? Here is what the tests measured.
- **5:31** One hundred and seventy-three automated tests pass. And twelve of twelve failure tests pass.
- **5:37** Errors were also planted on purpose. The checking caught one hundred and eighteen of one hundred and twenty.
- **5:43** Then came tests with real news and real AI. A separate AI model scored every sentence against its source. In the first run, twenty-five of twenty-six sentences were fully supported, and all twenty-six were relevant. Three of the eight questions got an answer.
- **6:01** The reason was simple: too few news sources. So the sources were increased, from two news feeds to eighteen.
- **6:08** In the second run, seven of eight new questions got an answer. One hundred and two of one hundred and seven sentences were fully supported by their source. And no reference was invented.
- **6:20** The system is also fast and affordable. A brief takes twelve to fifty-one seconds, and costs about thirteen US cents.
- **6:28** And it is reliable. In the live demo, a worker was stopped in the middle of a step, and the result was still saved exactly once.
- **6:36** Today, the platform works for current events. The same eight steps are designed for the next topic areas: company research, technology monitoring, economic analysis, and product comparisons. And for more languages.

## Closing

- **6:52** The idea is simple. You can trust a report when you can check every sentence yourself.
- **6:58** Masader. Any question. A report you can check.
