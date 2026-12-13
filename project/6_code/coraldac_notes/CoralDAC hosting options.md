# Keep Vercel, Modal, Supabase and R2, with three fixes

The current plan (Vercel Hobby for the Next.js app, Modal for the GPU pipeline, Supabase for database, sign-in and live updates, Cloudflare R2 for photos) is still the best fit for CoralDAC in late 2026, and it should cost **about $0 per month** at thesis-demo traffic. Each piece is the strongest free option in its category. Modal's free **$30 of compute per month** covers the whole demo workload of about 300 photos with room to spare. Supabase is the only free service found that offers Postgres in Singapore, magic-link sign-in, row-level ownership rules and live push in one product. R2 gives **10 GB free with zero download fees**. The plan does not work as-is, though. Three changes are required before the defense. First, Supabase's built-in email sender allows only **2 emails per hour, and only to your own team members**, so magic links will fail for real users until you connect a custom email service such as Resend or Brevo. Second, free Supabase projects **pause after about 7 days of low activity**, so you need a scheduled "keep-alive" ping or a paid month around the defense. Third, R2's public `r2.dev` address is **rate-limited and meant for development only**, so display photos should be served either through short-lived signed links or through a custom domain. Railway, which you asked about, has no GPUs and is not needed in this design; it only makes sense if you later want a small always-on Python server. Running the pipeline on free CPU servers is possible but slow, and making it faster by shrinking or quantizing the models would change the frozen thesis pipeline.

This report is built from four research notes fetched on 2026-11-12 (all source pages below were fetched that day unless stated). Items marked **[UNVERIFIED]** came from third-party pages or were not stated on the official page; check them yourself before relying on them. Prices are in USD.

## A short glossary for the terms used below

| Term | Plain meaning |
|---|---|
| Serverless | You upload code; the provider runs it only when called and bills per second. You never manage a server. |
| Scale-to-zero | When nobody is using the app, no machine is running and you pay nothing. The next request starts a machine. |
| Cold start | The wait while a scaled-to-zero machine starts and loads your models. For CoralDAC this is mostly loading 1-2 GB of weights. |
| Warm | A machine that is already running with models loaded, so a job starts at once. |
| PaaS | "Platform as a service": you push code from GitHub and the platform builds and hosts it (Vercel, Railway, Render). |
| Presigned URL | A temporary upload or download link signed by your server. The browser sends the photo straight to storage, without passing through your app. |
| RLS (Row Level Security) | Database rules such as "anyone may read; only the owner may edit or delete this row", enforced by Postgres itself. |
| Magic link | Sign-in by clicking a one-time link sent by email; no password. Needs an email-sending service. |
| SMTP | The standard way an app hands emails to a sending service (Resend, Brevo). |
| Egress | Data downloaded out of a service. Some providers charge for it; R2 does not. |
| Webhook | An automatic HTTP call one service makes to another when something happens (for example, "a new photo row was inserted"). |
| Realtime | The browser keeps a connection open and the database pushes changes to it, so results appear without refreshing. |

## Modal covers the GPU work for free; other GPU clouds cost a few dollars

The pipeline (3 YOLOv8m detectors, SAM 2.1 base, 6 ResNet50s) takes minutes per photo on a CPU, so the live demo needs a GPU. The right kind of GPU service for a thesis is **serverless with scale-to-zero**: you pay only for the seconds a job runs, and nothing while the app sits idle between demos. The research team's estimate, assuming 30-60 GPU-seconds per photo and about 300 photos, is **2.5 to 7.5 GPU-hours in total, or about $2-8 on any T4- or L4-class GPU** [ASSUMPTION: per-photo GPU time and cold-start time were not measured; benchmark one real job first].

Modal is the strongest choice. Its Starter plan has **no monthly fee and includes $30 of compute per month**, with a T4 at **$0.000164/s (about $0.59/h)** and an L4 at **$0.000222/s (about $0.80/h)** ([Modal pricing](https://modal.com/pricing)). That means the whole demo workload, even in the worst case with every job starting cold, fits inside one month's free credit. Modal also suits a beginner: you describe the environment in Python and run `modal deploy`, so you can pin the exact thesis versions (torch 2.14.1) instead of building Docker images by hand. Two items are open. Whether Modal requires a payment card on Starter is **[UNVERIFIED]**; directories disagree, and one older guide says the free credit is $5 without a card and $30 with one ([freetier.co](https://freetier.co/directory/products/modal); [vantaige.io](https://vantaige.io/ai-tool/modal)). Modal also bills CPU and memory on top of the GPU, at rates the fetched page did not show. Its academic program offers **up to $10k in credits to "graduate students, labs and researchers"** ([Modal pricing](https://modal.com/pricing)); as an undergraduate you may only qualify through your adviser's lab [ASSUMPTION].

| GPU service | Price for a T4/L4-class GPU | Free credit | Scale-to-zero | Notes for CoralDAC |
|---|---|---|---|---|
| **Modal** | T4 $0.59/h, L4 $0.80/h | **$30/month** | Yes | Best fit; Python-defined images; card requirement [UNVERIFIED] |
| RunPod Serverless | 16 GB tier $0.58/h, 24 GB (L4) $0.75/h | Not stated | Yes (flex workers) | Needs Docker; bills cold start and a 5 s idle tail ([RunPod docs](https://docs.runpod.io/serverless/pricing)) |
| Beam | RTX 4090 $0.69/h | $20/month | Yes | No T4/L4 listed; card not stated ([Beam pricing](https://www.beam.cloud/pricing)) |
| Baseten | T4 ~$0.63/h, L4 ~$0.85/h | Not shown | Not shown | ([Baseten pricing](https://www.baseten.co/pricing/)) |
| Google Cloud Run | L4 ~$0.0001867/s GPU only [UNVERIFIED] | GCP trial credits only | Yes | Only option with a GPU region in **Singapore**; steepest setup ([Cloud Run GPU docs](https://docs.cloud.google.com/run/docs/configuring/services/gpu)) |
| Replicate (private model) | T4 $0.81/h | None stated | No | **Bills idle time** too ([Replicate pricing](https://replicate.com/pricing)) |
| Koyeb | L4 $0.70/h | None for new users | Yes | Requires $29/month Pro plan ([Koyeb pricing](https://www.koyeb.com/pricing)) |
| HF ZeroGPU Space | Free | Visitor quotas | Yes | Gradio only; torch up to 2.13.0 only |
| Lightning AI | T4 $0.55/h, L4 $0.79/h | 30 credits (card needed for 25) | Not covered | ([Lightning pricing](https://lightning.ai/pricing)) |

Hugging Face ZeroGPU looks tempting because it is free, but it is a poor fit. GPU time comes out of each **visitor's daily quota: 2 minutes for anonymous users, 5 minutes for free accounts**, it is **"exclusively compatible with the Gradio SDK"**, and it supports PyTorch only up to **2.13.0** ([HF ZeroGPU docs](https://huggingface.co/docs/hub/spaces-zerogpu)). Using it would mean downgrading torch from the thesis version and replacing your Next.js frontend with Gradio. Student credit programs do not help with GPUs either: the GitHub Student Pack still gives **$100 of Azure credit with no card** ([GitHub Education Pack](https://education.github.com/pack)), but Microsoft forum answers say Azure for Students has a **GPU quota of zero** that cannot be raised ([MS Q&A](https://learn.microsoft.com/en-us/answers/questions/1352279/using-gpu-compute-resources-in-a-student-account)). Region matters little. Only Cloud Run documents a Southeast Asian GPU region, but a few hundred milliseconds of delay to a US server is irrelevant for a job that runs for a minute.

## Vercel keeps the frontend; Railway has no role unless you add a Python server

Vercel Hobby remains the right home for the Next.js 16 app. Its monthly allowances (**100 GB data transfer, 1 million function calls**) are far beyond demo traffic ([Vercel fair use](https://vercel.com/docs/limits/fair-use-guidelines)). Three limits shape the design. A Vercel Function accepts a request body of at most **4.5 MB**, so a 10 MB photo returns error 413 if it passes through your app; the browser must upload straight to storage with a presigned URL. Functions run for at most **300 seconds** on Hobby, so the app can never wait for inference; jobs must be asynchronous ([Vercel Functions limits](https://vercel.com/docs/functions/limitations)). Hobby is also restricted to **"non-commercial personal use"**, which a thesis meets, and a Hobby project cannot connect to a GitHub repository owned by an organization ([Vercel limits](https://vercel.com/docs/limits)). Alternatives are weaker: Netlify's free plan pauses all projects when its credits run out, Cloudflare Workers via OpenNext supports Next.js 16 but caps a free Worker at 3 MiB ([OpenNext](https://opennext.js.org/cloudflare)), and DigitalOcean's free tier covers static sites only ([DO pricing docs](https://docs.digitalocean.com/products/app-platform/details/pricing)).

Railway is a good beginner PaaS, but it solves a problem CoralDAC does not have. It has **never offered GPUs**; its GPU feature requests are still open ([Railway Station](https://station.railway.com/feedback/gpu-support-56d19c42)). Its plans are Free ($1 of usage a month, 0.5 GB RAM), a one-time $5 trial, and **Hobby at $5/month including $5 of usage**, with a Singapore region ([Railway pricing](https://railway.com/pricing); [Railway regions](https://docs.railway.com/deployments/regions)). Its natural role would be a small always-on FastAPI "dispatcher" that receives upload notifications and calls the GPU. In the recommended design, a Supabase webhook calls Modal directly, so that server is unnecessary. Railway also has drawbacks for a defense: Free, Trial and Hobby deployments were **paused first during several incidents** from November 2025 through mid-2026 ([Railway incident report](https://blog.railway.com/p/incident-report-november-25-2025); [IsDown history](https://isdown.app/status/railway/outage-history?page=2)), and Hobby users get no downtime credits ([Railway Station](https://station.railway.com/questions/postgres-hardware-outage-caused-producti-3d8b6302)). Running the PyTorch pipeline itself on Railway's CPUs would cost roughly **$60-120/month** for 4-8 GB of RAM kept on, from its rates of about $10 per GB-month and $20 per vCPU-month.

| App host | Free tier | Sleeps when idle | Python / GPU | Singapore | Role for CoralDAC |
|---|---|---|---|---|---|
| **Vercel Hobby** | Yes, non-commercial | No (functions are serverless) | Python functions; no GPU | Default region US East | **Keep for the frontend** |
| Railway | $1/month Free; Hobby $5 | Optional "serverless" sleep, may return 502 on wake ([docs](https://docs.railway.com/reference/app-sleeping)) | Python yes; **no GPU** | Yes | Optional dispatcher only |
| Render | Free web service | After 15 min; ~1 min to wake ([Render docs](https://render.com/docs/free)) | Python yes; no GPU | Yes | Alternative dispatcher; free Postgres expires after 30 days |
| Fly.io | No free tier; $1 trial | Auto-stop | GPUs **retired 2026-08-01** ([Fly GPU docs](https://fly.io/docs/gpus/getting-started-gpus/)) | Yes (pricier) | Not recommended |
| Netlify | Credit-based | Pauses at credit limit | No GPU | — | Weaker than Vercel |

## Supabase fits the database, sign-in and live updates, if you add email and a keep-alive

Supabase's free plan covers every data need at once: **500 MB Postgres, 50,000 monthly users, 200 concurrent realtime connections, 2 million realtime messages a month** and 500,000 Edge Function calls ([Supabase pricing](https://supabase.com/pricing)), hosted in **Singapore (`ap-southeast-1`)** ([Supabase regions](https://supabase.com/docs/guides/platform/regions)). Your access rules map directly onto RLS: a public read policy on stations, photos, detections and model_versions, and edit or delete allowed only where `auth.uid()` matches the photo's owner column. The GPU worker writes results with the private service-role key, and each browser subscribes to changes for the photo it is viewing, so results appear live.

The first required fix is email. The built-in sender is limited to **"2 messages per hour"**, sends only to members of your Supabase team, and is "not meant for production use"; magic links for real users need custom SMTP ([Supabase custom SMTP](https://supabase.com/docs/guides/auth/auth-smtp)). **Resend Free gives 3,000 emails a month (100 a day)** but sends to other people only from a verified domain you own ([Resend pricing](https://resend.com/pricing); [Resend docs](https://resend.com/docs/knowledge-base/403-error-resend-dev-domain)). **Brevo gives 300 emails a day** ([Brevo](https://www.brevo.com/features/email-api/)) and may work from a single verified sender address without a domain [UNVERIFIED], though third-party reviews mention Brevo branding and an account-approval wait ([dreamlit.ai](https://dreamlit.ai/blog/brevo-review)). Once custom SMTP is on, raise the email rate limit and add your Vercel URL to the redirect allow-list ([Supabase rate limits](https://supabase.com/docs/guides/auth/rate-limits)). Domain prices were not researched.

The second fix is pausing. Free projects with too little activity over 7 days are paused, an email warning arrives about a week before, and a paused project can be restored with its data for up to a year ([Supabase project pausing](https://supabase.com/docs/guides/platform/free-project-pausing)). The common workaround is a **GitHub Actions job that calls the Supabase API every 1-3 days** ([supabase-pause-prevention](https://github.com/travisvn/supabase-pause-prevention)). Supabase does not endorse it and does not say whether in-database cron jobs count as activity, so use an external ping. Upgrading to Pro (**$25/month**) is the only official guarantee; paying for the month of the defense is a reasonable insurance policy. Whether the free plan requires a card is not stated [UNVERIFIED].

| Option | Fit | Pauses | Magic link | Live push | Ownership rules |
|---|---|---|---|---|---|
| **Supabase Free** | Everything in one, Singapore | After ~7 days idle | Yes, with custom SMTP | Yes | Postgres RLS |
| Firebase Spark | Database yes; Storage and Functions need paid Blaze | None found | **5 emails/day** ([Firebase limits](https://firebase.google.com/docs/auth/limits)) | Yes | Security Rules |
| Neon + Neon Auth | Database and auth; no card ([Neon pricing](https://neon.com/pricing)) | Compute sleeps after 5 min | Bring your own email | Not built in | RLS or app code |
| Appwrite Cloud | 2 projects | After 7 days; **deleted after 90 days paused** ([changelog](https://appwrite.io/changelog/entry/2026-06-29)) | Yes | Yes | Document permissions |
| Convex | 1M calls, 0.5 GB ([Convex limits](https://docs.convex.dev/production/state/limits)) | Unknown | Via Convex Auth | Yes | Code |

## Postgres itself is the job queue; no extra service is needed

For about 300 jobs a dedicated queue service adds an account and an SDK without real benefit. The simple, reliable design uses the `photos` table: the upload inserts a row with `status='queued'`; a **Supabase Database Webhook**, which fires after an insert and posts the row as JSON ([Supabase webhooks](https://supabase.com/docs/guides/database/webhooks)), calls a Modal web endpoint [ASSUMPTION: Modal web endpoints were not covered in the notes]; Modal acknowledges at once, runs the pipeline, writes the detections and sets `status='done'` or `failed`; Supabase Realtime pushes the change to the browser. Webhook retries are not documented, so add a **pg_cron "sweeper"** every 5-10 minutes that re-sends rows stuck in `queued` or `running`, with a capped attempts counter ([Supabase scheduling](https://supabase.com/docs/guides/functions/schedule-functions)). Make the worker safe to re-run by replacing a photo's old detections before inserting new ones.

| Dispatch option | Free allowance | When to use it |
|---|---|---|
| **Status column + Database Webhook + pg_cron sweeper** | Inside Supabase Free | **Default** |
| Supabase Queues (pgmq) | Plan availability not stated ([docs](https://supabase.com/docs/guides/queues)) | If you want stricter delivery guarantees |
| Upstash QStash | 1,000 messages/day, retries built in ([pricing](https://upstash.com/pricing/qstash)) | If webhooks prove unreliable |
| Inngest | 50k executions/month, no card ([pricing](https://www.inngest.com/pricing)) | Overkill for 300 jobs |
| Trigger.dev | $5/month usage credit ([pricing](https://trigger.dev/pricing)) | Overkill for 300 jobs |
| Railway FastAPI dispatcher | Hobby $5/month | Only if you need custom server logic |

## R2 holds the photos, but skip r2.dev for anything people see

A few hundred photos of up to 10 MB plus display copies totals a few GB. That rules out the 1 GB free tiers of Supabase Storage and Vercel Blob. **Cloudflare R2 gives 10 GB-months free with no egress fees** ([R2 pricing](https://developers.cloudflare.com/r2/pricing/)). Browsers upload with presigned PUT links, which require CORS rules on the bucket and a signed content type that matches the file. These links **only work on the `<account>.r2.cloudflarestorage.com` endpoint, not on custom domains** ([R2 presigned URLs](https://developers.cloudflare.com/r2/api/s3/presigned-urls/)). Public access through `r2.dev` is **"rate-limited and should only be used for development purposes"**; production public access needs a custom domain managed in the same Cloudflare account ([R2 public buckets](https://developers.cloudflare.com/r2/buckets/public-buckets/)). The free choice is to keep the bucket private and have the app issue short-lived presigned GET links for display photos. If you buy a domain for Resend anyway, put it on Cloudflare and serve display copies from a subdomain. A payment method is very likely needed to enable R2: a September 2025 Cloudflare incident was titled "users unable to enable r2 on accounts without attached payment method" ([IsDown mirror](https://isdown.app/status/cloudflare/incidents/443977-users-unable-to-enable-r2-on-accounts-without-attached-payment-method)). Whether Philippine debit cards or PayPal work is [UNVERIFIED].

| Storage | Free storage | Download fees | Card | Beginner ease |
|---|---|---|---|---|
| **Cloudflare R2** | 10 GB | $0 | Likely yes | Medium (CORS, S3 keys) |
| Supabase Storage | 1 GB, 50 MB max file ([pricing](https://supabase.com/pricing)) | 5 GB + 5 GB cached | Not stated | High (signed upload URLs + RLS) |
| Backblaze B2 | 10 GB ([pricing](https://www.backblaze.com/cloud-storage/pricing)) | Free up to 3x storage | Not stated | Medium |
| Vercel Blob | 1 GB ([pricing](https://vercel.com/docs/vercel-blob/usage-and-pricing)) | 10 GB | Not stated | High; locked out for 30 days if exceeded |
| UploadThing | 2 GB ([pricing](https://uploadthing.com/pricing)) | Unlimited | Not stated | High |
| Firebase Storage | Paid Blaze plan only since Feb 2026 ([FAQ](https://firebase.google.com/docs/storage/faqs-storage-changes-announced-sept-2024)) | — | Yes | Medium |
| AWS S3 | Credits for 6 months only ([AWS](https://aws.amazon.com/free/)) | Paid | Not stated | Low |

### Map tiles: OSM or CARTO for streets, Esri or Mapbox for reef imagery

The standard OpenStreetMap tiles are allowed for a low-traffic app if you show attribution, leave the browser's Referer header intact and never bulk-download tiles; there is **no service guarantee** and access can be blocked without notice ([OSMF tile policy](https://operations.osmfoundation.org/policies/tiles/)). For a heatmap, a light basemap such as CARTO Positron reads well; CARTO allows **5 million requests a month for non-commercial use but has required a free key since September 2026**, requested by email with no card ([CARTO basemaps](https://carto.com/basemaps/)). For satellite imagery of reefs, Esri World Imagery through an ArcGIS Location Platform key offers **2 million free tiles a month** (late-2025 figures) ([Esri blog](https://www.esri.com/arcgis-blog/products/platform/announcements/basemap-sessions)) and Mapbox Raster Tiles **750,000 free requests a month** ([Mapbox pricing](https://www.mapbox.com/pricing)). Compare both at your real station coordinates, since image quality over specific Philippine reefs was not checked. Restrict browser keys to your domain.

| Tiles | Free allowance | Key / account | Satellite | Commercial use |
|---|---|---|---|---|
| OpenStreetMap | Best effort, no threshold | None | No | Allowed under policy |
| CARTO | 5M/month non-commercial | Free key by email | No | 1M/month |
| Esri World Imagery | 2M tiles/month | ArcGIS key | **Yes** | Yes (paid above free) |
| Mapbox | 750k raster tiles/month | Account + token | **Yes** | Yes |
| Stadia | 200k credits ([pricing](https://stadiamaps.com/pricing/)) | Domain-based | Paid plans only | Not allowed on free |
| MapTiler | 5k sessions ([pricing](https://www.maptiler.com/cloud/pricing/)) | Key | Unclear on free | Not on free |

## CPU-only hosting works only as a slow fallback

Free CPU hosting exists: Hugging Face's CPU Basic Space has **2 vCPU and 16 GB RAM** ([HF pricing](https://huggingface.co/pricing)), and Oracle's Always Free ARM allowance is now **2 OCPUs and 12 GB**, not the 4 OCPU / 24 GB still quoted in many guides. Oracle may also reclaim idle instances and often reports "out of host capacity" ([Oracle Always Free docs](https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm)). With the pipeline already taking 3-15 minutes per photo on your laptop, expect roughly **5-20 minutes per photo** on these hosts [ASSUMPTION, not benchmarked]. That is tolerable for an overnight queue, but painful in front of a panel. Speed-ups have a cost to the thesis. Exporting YOLOv8 and ResNet50 to ONNX keeps the same weights but still needs a parity check. INT8 quantization, or swapping SAM 2.1 base for SAM 2.1 tiny or MobileSAM, **changes model outputs**, so the deployed system would no longer be the frozen, tested pipeline (detector E3x combined, Stage 2 gray b20). Any such variant must be labelled a deployment variant and checked on validation data only, since the tests are spent.

## Three stacks, from simplest to safest

| | **A. Simplest for a beginner** | **B. Cheapest** | **C. Most robust for the defense** |
|---|---|---|---|
| Frontend | Vercel Hobby | Vercel Hobby | Vercel Hobby |
| GPU | Modal (T4) | Modal (T4) | Modal (L4), warmed before the defense |
| Database, auth, realtime, queue | Supabase Free | Supabase Free | **Supabase Pro for the defense month** |
| Photos | Supabase Storage (≤1 GB) | R2, private, presigned GET links | R2 with custom domain for display copies |
| Email | Brevo or Resend | Brevo single sender [UNVERIFIED] | Resend with your own domain |
| Keep-alive | GitHub Actions ping | GitHub Actions ping | Not needed on Pro |
| Map | OSM + Esri imagery | OSM/CARTO + Esri | CARTO + Esri, Mapbox as backup |
| Monthly cost | ~$0 | ~$0 | ~$25 for one month, plus a domain (price not researched) |
| Card likely needed for | Modal [UNVERIFIED] | Modal [UNVERIFIED], R2 (likely) | Modal, R2, Supabase Pro |
| Main risk | 1 GB storage fills at ~100-200 full-size photos | Brevo branding and approval; deliverability without a domain | Highest setup effort |

Stack A has the fewest accounts, because Supabase handles storage too, but its 1 GB cap limits it to a small demo set. Stack B is the current plan with only free changes. Stack C pays to remove the two failure points most likely to embarrass you on the day: a paused database and magic-link emails that never arrive. On the day itself, run one job about ten minutes before presenting so the Modal container is warm [ASSUMPTION: Modal's idle-shutdown timing was not researched], deploy and freeze the app days in advance, and keep a recorded run as a fallback.

## Conclusion

The current architecture is right; the risks sit in the small free-tier rules, not in the choice of services. The concrete changes are: connect custom SMTP before anyone else tries to sign in; add an external keep-alive or pay for Pro around the defense; serve photos through presigned GET links or a custom domain instead of `r2.dev`; set CORS on the bucket and upload directly from the browser; drop the planned Railway/FastAPI layer in favour of a Supabase webhook to Modal plus a cron sweeper; and pin torch 2.14.1 and the exact thesis weights in the Modal image so the deployed system is the frozen pipeline. One purchase does a lot of work: a single cheap domain, if you buy one, fixes email deliverability through Resend and gives R2 a production address.

Three checks remain before you commit: whether Modal and Cloudflare accept your Philippine card, the measured GPU time and cold start of one real photo on a Modal T4, and whether your adviser's lab can apply for Modal's academic credits. If a card turns out to be impossible, the fallback is Stack A with fewer, resized display photos, but resizing changes what the pipeline sees, so the originals should still go through at full resolution.
