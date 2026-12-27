# IDMC access
Email ch.datainfo@idmc.ch:

> Subject: API access request for a student project
>
> Hello, I am Sakshi, a Computer Engineering student at Cummins College of Engineering for Women, Pune. I am building a non-commercial early-warning project on disaster displacement in India and Asia. Could I get a client_id for the GIDD and IDU APIs? I will credit IDMC as the source. Thank you.

After approval, copy `.env.example` to `.env` and fill in the ID and endpoint URLs.

Integration plan: save raw JSON, inspect its fields, keep disaster records only, match dates and locations to states,
report unmatched records, then decide whether state-level coverage is enough to train on.
