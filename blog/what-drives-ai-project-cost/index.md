# What drives the cost of an AI project

By Atam Singh, AIDA Consulting Solutions. Published December 21, 2026. Topic: Cost and payoff.

The AI model is rarely the expensive part of an AI project. The cost comes from the state of your information, the number of systems involved, how much checking the answers need, and who keeps it all running afterwards.

## Why two quotes for the same idea look so different

Ask two firms to price “an assistant that answers customer questions” and the numbers can be far apart. Usually neither is wrong. They have made different assumptions about what sits underneath the idea: where the answers come from, what the assistant is allowed to do, and what happens when it is unsure.

I am not going to quote prices here, because a price without a scope tells you nothing. What I can do is show you what moves the number, so you can read a quote properly and shrink it before you ask for one.

## The state of your information

This is the largest driver, and the one most often left out of a first estimate. An AI tool answers from whatever it is given. If your price list lives in four spreadsheets, your policies in old email threads and your customer records in two systems that disagree, somebody has to sort that out before the tool can be trusted.

That work is ordinary and unglamorous: finding the current version, removing duplicates, agreeing on what a term such as “active customer” means. On one project I built a data quality framework with more than 200 automated rules across more than 30 datasets, and its whole purpose was to catch problems in the information before anyone relied on it. I wrote about the smaller-scale version of this in [what AI-ready data means for a 30-person company](https://www.aidaconsulting.ca/blog/what-ai-ready-data-means/).

The good news is that this cost is the one you control most. Information that is already in one place, current and owned by a named person makes every later step cheaper.

## How many systems it has to touch

A tool that reads a folder of documents and answers questions is one thing. A tool that reads an email, looks up a price in your accounting package, checks stock in another system and writes a draft quote into your CRM is something else. Each connection has to be built, secured, tested and kept working when the software on the other end changes.

Reading is also cheaper than acting. A tool that only suggests is simpler to build and safer to run than one that sends the email, updates the record or issues the credit. Each action it can take on its own needs rules about when it may do so and a record of what it did.

## How wrong it is allowed to be

A tool that drafts internal meeting summaries can be wrong now and then, and someone will notice and fix it. A tool whose answers reach customers, or affect money or safety, cannot. The closer you need to get to “always right”, the more of the budget goes to checking, not to the AI itself.

Checking takes several forms: fixed rules, a set of test questions with known answers, a second AI model that grades the first, and a person who reviews the cases that matter. I led the build of AI software that interprets lab results for practitioners, and human review and automated grading of answers were built into that system. A quote that includes this work will look higher than one that leaves it out. It is also the one more likely to describe a tool you can rely on.

## What it costs after launch

The build is a one-time cost. Running the tool is not. There are usage charges from the AI model provider, which grow with how much the tool is used and how much text it reads each time. There is hosting. And there is the time of whoever owns it: keeping its information current, watching the quality of answers, and adjusting it when the underlying models change.

These costs can drift upward without anyone deciding they should. On one project I automated the auditing of cloud spending, and it produced substantial savings. Ask for an estimate of monthly running costs alongside the build cost, and ask what would make it rise.

## How to make the number smaller before you ask

Most of the cost drivers above can be reduced by decisions you make before a single line of software is written.

**Diagram: Five decisions that shrink an AI project before you ask for a quote.** Each decision removes guesswork from the estimate. The quote comes last, once the scope is something a person could describe in a sentence.

1. Pick one task: One sentence that names the input and the output (done by a person)
2. Gather the information: Current versions, in one place, with an owner (done by a person)
3. Suggest or act: Decide what the tool may do on its own (done by a person)
4. Name the checker: Someone who reviews answers and owns the tool (done by a person)
5. Ask for a quote: Build, running cost and data assumptions, separately

Start with one task, written as one sentence. “Draft replies to warranty questions using our warranty policy” can be priced. “Use AI in customer service” cannot. Then gather the information that task needs and put it in one place. Decide whether the tool will suggest or act, and name the person who will check its work and own it afterwards. Only then ask for a quote.

A narrow first project is not a lesser one. It gives you a working tool, real evidence about what helps, and a much better basis for pricing the next step. Sometimes it also shows that a tool you already pay for covers the task, which I covered in [buy an AI tool or build your own?](https://www.aidaconsulting.ca/blog/buy-or-build-ai-tools/)

This is also why our own work begins with a conversation and then a short assessment with a fixed scope, where the fee is quoted before work starts. The [AI consulting](https://www.aidaconsulting.ca/ai-consulting/) page describes how that works.

## What to do this week

1. Write the task you want help with as one sentence that names the input and the output.
2. List where the information for that task lives today, and mark which copy is the current one.
3. Count the systems the tool would need to read from and write to. Cross off any that are not essential for a first version.
4. Decide what happens when the tool is wrong: who would notice, and what it would cost you.
5. When you ask for a quote, ask for three things separately: the build, the monthly running cost, and what is assumed about your data.

## Get in touch

- Book a 30-minute call with Atam Singh: https://calendly.com/atamsingh-aidaconsulting/30min
- Send a message through the contact form: https://www.aidaconsulting.ca/#contact
- LinkedIn: https://www.linkedin.com/in/atamsingh

AIDA Consulting Solutions is an AI and data consultancy based in Ottawa, Ontario, working with businesses in Ottawa, Toronto, Montreal and across Canada.

---

This is the plain-text version of https://www.aidaconsulting.ca/blog/what-drives-ai-project-cost/, generated from the same content for AI agents and other software. Every page on the site is listed at https://www.aidaconsulting.ca/llms.txt
