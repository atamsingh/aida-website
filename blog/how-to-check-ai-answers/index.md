# How to tell if an AI answer is right

By Atam Singh, AIDA Consulting Solutions. Published December 29, 2026. Topic: AI agents and assistants.

A wrong AI answer looks exactly like a right one: same tone, same confidence, same tidy formatting. You find the difference by testing the tool on questions you already know the answers to, then having a person review the answers that matter.

## Why you cannot tell by reading

When a new employee is unsure, you can usually hear it. They hesitate. AI tools give you far fewer of those signals. They produce the wording most likely to fit your question, and fluent wording comes easily whether or not the facts underneath are correct.

Asking the tool “are you sure?” does not settle it either. It may defend a wrong answer or abandon a right one. Confidence, in either direction, is not evidence.

What works is what you would do with any new process: decide what a good result looks like, check it against known cases, and keep an eye on it afterwards. That takes no technical background, only someone who knows your business well enough to say what the right answer is.

## Decide what “right” means first

Suppose you have an assistant that answers staff questions from the employee handbook. Someone asks how much notice they need to give for vacation. A useful answer has to pass several tests at once:

- **Correct:** it matches what the handbook says.

- **Current:** it comes from this year’s handbook, not an old copy still sitting in the shared drive.

- **Complete:** it mentions the exception for busy season, if there is one.

- **Traceable:** it shows which document and section it used, so a person can look.

- **Honest about gaps:** if the handbook does not cover the question, it says so and does not guess.

The last two are easy to forget and worth insisting on. An answer that points to its source is quick to check. Open the source when it matters, though, because a tool can cite a real document and still misread it.

## Build a small answer key

The most useful testing tool is a list of real questions with the correct answers written beside them. A spreadsheet with three columns is enough: the question, the right answer, and where that answer comes from.

Take the questions from real life: the shared inbox, the front desk, the things new hires ask in their first month. Thirty is a reasonable start. Then add some that are deliberately awkward:

- A question with a typo, or phrased the way a customer would phrase it.

- A question where two of your documents disagree.

- A question your documents do not answer at all. The right response is “I don’t know”.

- A question the tool should decline, such as one about a colleague’s pay.

Run the whole list and have someone who knows the subject mark each answer right, partly right or wrong. Look at the wrong ones individually, because the total hides what matters. Several clumsy sentences may be tolerable. One wrong refund amount may not be.

The mistakes also tell you where to look. If the answer came from an outdated file, the fix is in your documents, not in the AI. I cover that side in [what AI-ready data means](https://www.aidaconsulting.ca/blog/what-ai-ready-data-means/).

## Match the review to the risk

Once the tool is in use, nobody has time to check everything, and nobody needs to. Sort the work by what a mistake would cost.

For internal drafts and summaries, the person using the answer is the reviewer, and a quick read is enough. For anything that goes to a customer, moves money or commits the business, a person approves it before it leaves. For decisions about someone’s health, job or legal position, a qualified person makes the decision, and the AI at most helps them prepare.

**Diagram: How an AI answer gets checked before anyone relies on it.** The person sees only the answers where a mistake would hurt, and each correction makes the next round of testing better.

1. AI drafts an answer: It shows the document it used
2. Risky answers are held: Money, customers, commitments, or no clear source
3. A person decides: Checks the source, then approves or corrects (done by a person)
4. Mistakes join the answer key: The same question is tested every time after (done by a person)

Review only works if the reviewer is really reviewing. If someone has to approve a long queue of answers that are nearly always fine, they will start clicking through. Keep the queue short and show the source beside each answer.

## When a second AI can help

When the volume grows, a second AI model can grade the first one’s answers. People in the field call this an “LLM judge”. It gets the question, the source material and the answer, and it checks specific things: is every claim supported by the source, is anything missing, did the answer stay on topic?

I led the build of AI software that interprets lab results for practitioners, and it combined this kind of automated grading with human review. The automated judge can look at every answer and flag the doubtful ones. The person handles what was flagged and carries the responsibility.

A judge can be wrong too, so it needs its own check: compare its grades with a person’s on the same set of answers before you lean on it. At low volume, skip it. A person and a spreadsheet will do.

## Keep checking after launch

A tool that passed in the spring can slip by the fall without anyone touching it. Your price list changes, a policy is replaced, or the supplier updates the AI model behind the product. Run your answer key again whenever one of those things happens, and on a regular schedule in between.

Between runs, look at a small random sample of real answers, not only the ones people complained about. Many wrong answers never produce a complaint, because the person who received them had no reason to doubt them. When you find a mistake, add that question to the answer key so it is tested every time from then on.

Sometimes the testing tells you not to go ahead. If checking an answer takes as long as writing it, or if no error at all is acceptable, a fixed rule, a calculator or a well-organized page may serve you better than AI. Better to learn that before launch than after.

## What to do this week

1. Pick one AI tool your team already uses and write down the three kinds of questions it gets most often.
2. Collect ten real questions, write the correct answers beside them, and note where each answer comes from.
3. Add two questions the tool should not be able to answer, and see whether it admits it.
4. Run all twelve, mark the results, and trace each wrong answer back to its cause.
5. Write one sentence stating which answers a person must approve before they leave the building, and name that person.

If you are planning something larger, build the answer key before you build the tool. It gives you a fair way to judge any product or supplier, including the [AI assistants and agents](https://www.aidaconsulting.ca/ai-agents/) I build.

## Get in touch

- Book a 30-minute call with Atam Singh: https://calendly.com/atamsingh-aidaconsulting/30min
- Send a message through the contact form: https://www.aidaconsulting.ca/#contact
- LinkedIn: https://www.linkedin.com/in/atamsingh

AIDA Consulting Solutions is an AI and data consultancy based in Ottawa, Ontario, working with businesses in Ottawa, Toronto, Montreal and across Canada.

---

This is the plain-text version of https://www.aidaconsulting.ca/blog/how-to-check-ai-answers/, generated from the same content for AI agents and other software. Every page on the site is listed at https://www.aidaconsulting.ca/llms.txt
