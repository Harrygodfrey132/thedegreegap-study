---
title: "You're in | The Degree Gap"
description: "Thank you for signing up to The GCSE Summit. Your joining link is on its way by email."
layout: "webinar-next"
# Where a parent lands after registering for The GCSE Summit (January 2027):
# the webinar form sends every parent here (redirect_parent on
# content/webinars/january-2027.md), ticked or not. A few one-tap questions,
# then the free 15-minute call for parents who want support in the next few
# weeks. School staff go to /webinar-thanks-summit/ instead and never see it.
webinar_ref: "/webinars/january-2027"
cal_url: "https://cal.com/thedegreegap/15min"
# One real review per worry, at the top of the screen after a parent picks it.
# Each quote is copied by script from data/reviews.yaml or reviews-trustpilot.yaml:
# a word-for-word part of that reviewer's text, or the whole review when there is
# no quote. layouts/_default/webinar-next.html checks it and stops the build if not.
worry_reviews:
  "Grades":
    name: "Chamarika"
    quote: "My son had a predicted 4-5 in Physics and he managed to turn this around and made it an 8 within roughly two months of tutoring."
  "Confidence":
    name: "Dawn Lattimer"
  "Exam technique":
    name: "Jo Gourley"
  "Motivation":
    name: "Omo"
    quote: "My son, who is in Year 10, really struggled with English and was completely disengaged from the subject. However, after six months of working with Malvina, he has improved from a grade 5 to a 6/7.\n\nI honestly can’t believe I’m saying this, but he now looks forward to his lessons."
  "Something else":
    name: "Ellen Logan"
    quote: "After lots of recommendations we booked a chat with Harry who listened to my daughters needs and gave a selection of tutors to choose from. He made it clear that if it didn’t feel like a good match we could try other tutors."
# Where a review fits the subject as well as the worry, it wins. Same rules:
# copied by script from data/reviews*.yaml, checked word for word at build.
subject_reviews:
  "Confidence|Maths":
    name: "Ellen Logan"
    quote: "We opted for Avery and she was a complete star, listened, made it simple, set good homework and gave my daughter her confidence back in her abilities and gave her the confidence to face Maths GCSE exams."
  "Grades|Maths":
    name: "Chris Smith"
    quote: "My daughter passed both English and Maths GCSE (4 and 5's). We are extremely grateful to your team especially Avery for the support she gave her in both subjects."
  "Grades|More than one":
    name: "Chris Smith"
    quote: "My daughter passed both English and Maths GCSE (4 and 5's). We are extremely grateful to your team especially Avery for the support she gave her in both subjects."
  "Grades|English":
    name: "Omo"
    quote: "My son, who is in Year 10, really struggled with English and was completely disengaged from the subject. However, after six months of working with Malvina, he has improved from a grade 5 to a 6/7."
bare: true
hide_whatsapp: true
robots: "noindex, follow"
sitemap:
  disable: true
---
