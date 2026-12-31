# What AI-ready data means for a 30-person company

By Atam Singh, AIDA Consulting Solutions. Published December 10, 2026. Topic: Data foundations.

“AI-ready data” sounds like a project for a company with a data team. For a business of 30 people it means something smaller and more useful: the few records an AI tool would read are in one place, mean one thing, and someone owns them.

## More businesses are planning for AI

Interest is rising quickly. In its [third-quarter 2026 Canadian Survey on Business Conditions](https://www150.statcan.gc.ca/n1/daily-quotidien/260831/dq260831a-eng.htm), Statistics Canada found that 25.2% of businesses plan to use AI in the next 12 months. That is up from 14.5% a year earlier and 10.6% two years earlier. Over the same period, the share with no plans at all fell from 71.8% to 52.7%.

**Chart: Canadian businesses planning to use AI in the next 12 months.** Share of Canadian businesses, third quarter of each year. The rest were unsure or gave no answer.

| | Plan to use AI | No plans |
|---|---|---|
| Q3 2024 | 10.6% | 71.8% |
| Q3 2025 | 14.5% | 66.7% |
| Q3 2026 | 25.2% | 52.7% |

Source: [Statistics Canada, Canadian Survey on Business Conditions, third quarter 2026](https://www150.statcan.gc.ca/n1/daily-quotidien/260831/dq260831a-eng.htm)

Plans are the easy part. Whether a first project works usually depends on what the AI is given to read, and that is where most of the work sits. I wrote about why projects stall in [why most AI projects fail](https://www.aidaconsulting.ca/blog/why-ai-projects-fail/); this post is about what to do before you start.

## What AI-ready means at your size

For a large company, getting data ready for AI can mean a warehouse, a catalogue and a team to run them. For a business your size it is much narrower. You do not need all of your data ready. You need the data behind one task ready.

If the first project is an assistant that answers staff questions, the data is your handbook, your price list and a few policy documents. If it is a tool that drafts quotes, the data is your products, your prices and past quotes. Pick the task first, then look only at what that task needs.

Data is ready when four things are true:

- **It lives in one known place.** Not in three versions across email, a shared drive and someone’s desktop.

- **It means one thing.** “Customer”, “active” and “revenue” have one agreed definition, written down.

- **It is current.** There is a date on it, and an old version cannot quietly win.

- **Someone owns it.** One person is responsible for keeping it right, and everyone knows who.

## The four steps, in order

The order matters more than the tools. Each step is cheap on its own, and skipping one is what makes the AI look unreliable later.

**Diagram: Getting the data behind one task ready for AI.** Do this only for the data your first AI task needs, not for everything you have.

1. List the sources: Every place the task's information lives today
2. Pick the copy that wins: Retire the others, and name an owner
3. Write the definitions: One plain meaning for each term
4. Check a sample weekly: Catch problems before customers do (done by a person)

The first step is a list, not software: for the task you picked, write down each source of information and where it lives today. Most owners are surprised by how many copies turn up. The second step is choosing which copy wins and retiring the rest. The third step is writing the definitions down in plain words, which is where most disagreements surface. The last step is the one people skip: a person checks a sample of what the AI produces each week, so problems are caught early instead of being found by a customer.

## The usual problems, and what they cost

The most common problem is duplicates. The same customer appears three times with three spellings, and an AI tool counts three customers. I covered how that happens in [why you have three versions of every customer](https://www.aidaconsulting.ca/blog/three-versions-of-every-customer/). The fix is to pick one system as the master list and clean the others against it.

The second is stale documents. An assistant that answers from last year’s price list is worse than no assistant, because it sounds confident. Put a date and an owner on every document the AI reads, and remove old versions rather than archiving them beside the new ones.

The third is missing fields: quotes without a product code, invoices without a customer number. AI can sometimes fill gaps, but you then have to check every guess. It is usually cheaper to make the field required in the system where the record is created.

## How to keep it ready

Data that is cleaned once drifts back within months. On one project I built a framework of more than 200 automated checks that watched over 30 datasets and flagged problems before anyone relied on the numbers. A business your size needs a far smaller version of the same idea: a handful of rules, such as “every invoice has a customer number” or “no two customers share an email address”, checked automatically every night.

The weekly human check from the diagram is the other half. Automated rules catch broken records. A person reading a sample of real answers catches the things rules miss, like a policy that changed but was never updated. If you want help setting up either, that is the work described on our [AI-ready data](https://www.aidaconsulting.ca/ai-ready-data/) and [data engineering](https://www.aidaconsulting.ca/data-engineering/) pages.

## When to skip this

If no task you would hand to AI depends on your own records, there is nothing to get ready yet. Drafting emails or summarizing a public report works fine with general tools. Do the preparation when you pick a task that needs your information, and only for that task.

## What to do this week

1. Pick one task you would most like AI to help with, and write it down in one sentence.
2. List every source of information that task would need, and where each one lives today.
3. For each source, choose the one copy that wins and name the person who owns it.
4. Write a one-line definition for any word on that list that two people might read differently.
5. Put a recurring 15-minute slot in someone’s calendar to check a sample of results once the tool is running.

## Get in touch

- Book a 30-minute call with Atam Singh: https://calendly.com/atamsingh-aidaconsulting/30min
- Send a message through the contact form: https://www.aidaconsulting.ca/#contact
- LinkedIn: https://www.linkedin.com/in/atamsingh

AIDA Consulting Solutions is an AI and data consultancy based in Ottawa, Ontario, working with businesses in Ottawa, Toronto, Montreal and across Canada.

---

This is the plain-text version of https://www.aidaconsulting.ca/blog/what-ai-ready-data-means/, generated from the same content for AI agents and other software. Every page on the site is listed at https://www.aidaconsulting.ca/llms.txt
