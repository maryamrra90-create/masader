# Masader demo video: narration transcript

Video: `Masader_Demo.mp4`, 5 min 21 s, 1920×1080. The narration is an AI-generated voice (Kokoro text-to-speech, voice `af_heart`) reading the text below. It is not Mariam Alshamsi's voice. Times are minutes:seconds in the video.

## Opening: the problem

- **0:00** Ask an AI about this week's news, and you get an answer in seconds.
- **0:05** But can you check it? In a 2025 study by the European Broadcasting Union, forty-five percent of AI news answers had at least one significant problem.
- **0:16** Fast answers are easy. Trusting them is the hard part.
- **0:20** This is Masader. Arabic for sources.
- **0:23** It writes a short news brief, where every sentence points to the passage it came from. And a sentence with no source does not ship.

## Who it is for

- **0:33** Masader is built for people who brief other people. Analysts. Policy officers. Newsroom researchers.
- **0:41** Every week, they face more reporting than anyone can read, and one page to write.
- **0:46** Masader reads the week's coverage and returns that page. Every finding carries a label: corroborated, single source, or disputed.
- **0:55** And every finding links to the exact passage behind it. So the reader never has to take the brief's word for it.

## How it works

- **1:03** Under the hood, a request moves through eight small stages, on two pools of workers.
- **1:08** Four stages need no model at all. The other four reach Claude through one gateway, which holds the budget, the retries, and the fallback.
- **1:17** The model writes. But fixed rules, and a second, different model, check every sentence before it can appear.
- **1:24** And failure is planned for. A stage may retry, but only the worker holding the current lease can commit its result.

## Live demo (screen recording of the running system)

- **1:33** Now the real system, recorded live. Real Claude models. Live news feeds. Nothing is mocked.
- **1:40** First, it collects today's headlines, from eighteen feeds and a news search. Two requests are refused, and the log says so. Nine hundred and fifty-one new items are stored.
- **1:55** A requester types a topic and a question. Before any work starts, a planner asks about anything unclear. Which Etihad do you mean, the airline or the railway?
- **2:08** Then eight stages run. Eighteen seconds later, the brief is delivered, for about seven cents.
- **2:16** At the top, a notice: no person has reviewed it yet. Below, two findings, each with a reference.
- **2:25** Publishing needs a reviewer. The requester tries, and is refused. With the reviewer's key, the brief becomes a public page.
- **2:37** Now the part that matters. Pick a sentence, and click its reference.
- **2:43** Here is the publisher, the date, and the exact passage that supports it. The label, single source, low reliability, comes from fixed rules, not from the model's opinion.
- **2:56** One more click opens the original article. And the method section lists every model and version that was used.
- **3:06** It does not always say yes. This oil brief was held for human review, because a quarter of its statements failed the check. And this request found nothing it could support, so the brief is empty, and says so.
- **3:20** Last, a crash test. While a request is running, we kill the worker, mid-stage.
- **3:28** The stage still says running, but its lease is counting down. When it expires, a new worker takes the stage over. Attempt two.
- **3:38** The request finishes, and is delivered once, not twice.

## Results as measured

- **3:51** So, how good is it? Here is what was measured, not what was hoped.
- **3:55** One hundred and seventy-three automated tests pass, on a real database, real queues, and real workers. Twelve of twelve failure drills pass.
- **4:05** Then, eight fresh requests with real Claude models. Twenty-five of twenty-six sentences were fully supported, and all twenty-six were relevant. But only three of the eight requests produced any findings.
- **4:18** The five empty briefs were traced. The checking was not the cause. The sources were. So the sources were widened, from two news feeds to eighteen.
- **4:27** On eight new requests, seven got an answer. One hundred and two of one hundred and seven sentences were fully supported. And no citation was invented.
- **4:37** The limits stay on screen. One run. An automated judge, not yet people. Two briefs held for review. The validator still removes some correct sentences. And the release check did not pass: nine of thirteen checks. So both versions remain unpromoted candidates.
- **4:55** Careful first. Then useful. Human scoring, and fixing those checks, come next.

## Vision and credits

- **5:02** The vision is simple. A brief you can trust, on any topic, because you never have to trust it blindly.
- **5:09** Masader. Every sentence shows its source. Or it doesn't ship.
