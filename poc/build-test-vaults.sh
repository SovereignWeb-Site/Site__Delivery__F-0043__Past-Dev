#!/usr/bin/env bash
# How tc1 and tc2 were built; run beside vault2past.py.
set -e
w(){ mkdir -p $(dirname $1); printf -- "---\noccurred: %s\n---\n%s\n" "$2" "$3" > $1; }
rm -rf tc1 && sgit init tc1 >/dev/null && cd tc1
w pilot/budget.md 2026-03-02T10:00:00Z "Kick-off note: the pilot budget is 60k, approved by the steering group."
w pilot/owner.md 2026-03-02T10:00:00Z "The pilot is owned by the platform team."
w pilot/go-live.md 2026-04-01T09:00:00Z "Plan: the pilot goes live on 1 September 2026."
sgit commit "kick-off" >/dev/null
w pilot/budget.md 2026-06-15T16:00:00Z "Review: the pilot budget moved from 60k to 40k after the June review."
w pilot/go-live.md 2026-08-10T09:00:00Z "Change: the pilot go-live moved from 1 September to 1 November 2026."
sgit commit "june and august changes" >/dev/null
w pilot/owner.md 2026-09-01T09:00:00Z "Hand-over: the pilot is now owned by the data team, not the platform team."
w pilot/go-live.md 2026-10-20T09:00:00Z "Change: the pilot go-live moved again, from 1 November to 15 November 2026."
sgit commit "september and october changes" >/dev/null
cd .. && rm -rf tc2 && sgit init tc2 >/dev/null && cd tc2
w past-dev/pricing.md 2026-12-06T12:00:00Z "past.dev pricing, as read on 6 December 2026: 50,000 free credits once, or 200,000 with a work email. One credit per 350 bytes ingested."
w web-summit/event-site.md 2026-10-30T12:00:00Z "The brief for the Web Summit team said none of the event site existed yet, and its address was still to be settled."
w deals/hyperexponential.md 2026-12-15T09:00:00Z "A LinkedIn post said Guidewire agreed in October to buy hyperexponential for up to 2.1 billion dollars."
w newsroom/panto-title.md 2026-12-16T14:10:28Z "The pantomime article is titled: The room is part of the show: what a pantomime taught me about the value of live performance."
sgit commit "first readings" >/dev/null
w web-summit/event-site.md 2026-10-31T12:00:00Z "Correction: web-summit.sgit.ai has been live since 28 October 2026, with its six vaults."
w newsroom/panto-title.md 2026-12-16T15:48:10Z "The pantomime article was retitled: The room is part of the show: why the value of a live performance is that every one is unique."
w deals/hyperexponential.md 2026-12-16T12:00:00Z "Guidewire's SEC filing gives 1.7 billion dollars in cash for hyperexponential, plus up to 400 million dollars if revenue targets are met. The deal is signed, not closed."
w past-dev/pricing.md 2026-12-16T12:00:00Z "past.dev pricing, as read on 16 December 2026: 10,000 free credits once, or 40,000 with a work email. One credit per 350 bytes ingested; one credit per recall on Pay as you go."
sgit commit "later readings and corrections" >/dev/null
cd ..
# dry runs (no key needed): python3 vault2past.py plan tc1 pilot --mode append ; python3 vault2past.py plan tc2 news --mode append
