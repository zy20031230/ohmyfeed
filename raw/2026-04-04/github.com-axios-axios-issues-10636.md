---
title: "Post Mortem: axios npm supply chain compromise · Issue #10636 · axios/axios"
url: https://github.com/axios/axios/issues/10636
source_url: https://news.ycombinator.com
source_type: web
fetched_at: 2026-04-04T09:08:27.896620+00:00
note: "[deep] via https://news.ycombinator.com: 只关注 AI、创业相关的帖子"
---

# Post Mortem: axios npm supply chain compromise · Issue #10636 · axios/axios

-
-
Notifications
You must be signed in to change notification settings - Fork 11.6k
Description
Post Mortem: axios npm supply chain compromise
Date: March 31, 2026
Author: Jason Saayman
Status: Remediation in progress
On March 31, 2026, two malicious versions of axios (1.14.1 and 0.30.4) were published to the npm registry through my compromised account. Both versions injected a dependency called plain-crypto-js@4.2.1
that installed a remote access trojan on macOS, Windows, and Linux.
The malicious versions were live for about 3 hours before being removed.
Are you affected?
Check your lockfile:
grep -E "axios@(1\.14\.1|0\.30\.4)|plain-crypto-js" package-lock.json yarn.lock 2>/dev/null
If anything comes back, treat that machine as compromised:
- Downgrade to
axios@1.14.0
(or0.30.3
for 0.x users) - Delete
node_modules/plain-crypto-js/
- Rotate every secret, token, and credential on that machine
- Check your network logs for connections to
sfrclak[.]com
or142.11.206.73
on port 8000 - If this happened on a CI runner, rotate any secrets that were injected during the affected build
If you were already pinned to a clean version and didn't run a fresh install between 00:21 and 03:15 UTC on March 31, you're fine.
For detailed remediation guidance, including CI/CD-specific steps, see:
- StepSecurity: full technical analysis and remediation
- Snyk: advisory and scanning guidance
- Socket: Supply Chain Attack on Axios Pulls Malicious Dependency from npm
What happened
The attacker gained access to the lead maintainer's PC through a targeted social engineering campaign and RAT malware. This gave them access to the npm account credentials, which they used to publish the malicious versions.
The attack followed patterns documented in similar campaigns targeting open source maintainers.
Resolution
Complete wipe of all lead maintainer devices as well as resetting of all credentials. This includes all accounts irrespective of platform, both personal and all other capacities.
What's changing
To prevent this from happening again, these are the changes being made:
| Action | Type |
|---|---|
| Reset of all devices and credentials | Prevention |
| Immutable release setup | Prevention |
| Proper adoption of OIDC flow for publishing | Prevention |
| Improvement of overall security posture | Prevention |
| Updating of all GitHub actions to adopt best practices | Prevention |
This list is not the end. We will continue actively working on improving security beyond these items.
Attack Timeline
I don't have an exact timeline for when the initial compromise occurred, but this is the sequence of events for the package itself:
- About 2 weeks before March 31: social engineering campaign initiated against the lead maintainer
- March 30, 05:57 UTC:
plain-crypto-js@4.2.0
published to npm - March 31, 00:21 UTC:
axios@1.14.1
published withplain-crypto-js@4.2.1
injected - March 31, around 01:00 UTC:
axios@0.30.4
published with the same payload - March 31, around 01:00 UTC: first external detections
- March 31, around 01:00 UTC: community members file issues reporting the compromise. The attacker deletes them using the compromised account.
- March 31, 01:38 UTC: axios collaborator DigitalBrainJS opens PR chore(ci): add deprecate action; #10591 to deprecate the compromised versions, flags the deleted issues to the community, and contacts npm directly
- March 31, 03:15 UTC: malicious versions removed from npm
- March 31, 03:29 UTC:
plain-crypto-js
removed from npm
For detailed technical timelines:
Lessons learned
We are actively investigating how unauthorized access was obtained and reviewing all aspects of our security posture and access controls. While we do not have confirmed details to share at this time, this incident reinforces the need for continuous monitoring, strong account protections, and vigilance across both project infrastructure and individual maintainer environments.
We will continue to strengthen our practices in alignment with industry best practices and in collaboration with groups such as the OpenJS Security Working Group.
Security posture should be continuously monitored and improved. Specifically from this incident:
- Publishing directly from a personal account was a risk that could have been avoided. The OIDC flow and immutable release setup we are now adopting should have been in place before this happened.
- There was no automated way to detect an unauthorized publish. Detection depended entirely on the community noticing.
- Open source maintainers with high-impact packages are active targets for sophisticated social engineering. Hyper vigilance is needed both on the registry and in a personal capacity.
Summary for broarder audience
We can confirm that two compromised versions of Axios were briefly made available through a widely used software download system due to unauthorized access to the lead maintainer's account, not a change to the underlying code.
We are working with the companies that operate this system, along with security experts, to investigate and contain the issue. Organizations that installed these versions should remove them immediately and treat affected systems as potentially compromised, including rotating any sensitive credentials.
This was the result of a compromised lead maintainer's account, and we are actively investigating how access was obtained. We do not have confirmed details to share at this time.
Acknowledgments
Thanks to @DigitalBrainJS for acting fast when the compromised account had higher permissions than his own and for getting npm to take action. Thanks to Open Source Community and the npm security team for their fast response.
The malicious versions have been removed from npm and are no longer infecting users. The immediate incident is resolved. We are actively working on the security improvements listed above to prevent this from happening again.
I'll update this as the investigation progresses. Questions welcome in this thread.
Activity
RoseSecurity commentedon Apr 2, 2026
Thanks for your transparency throughout this. It's not fun, but glad to see the security posture improving as a result and I think these are really important lessons that we should take as an open source community.
corneliusroemer commentedon Apr 3, 2026
Thanks for the writeup. Most of the stuff you mention here is already public knowledge. Would be great if you could add things that aren't publicly known yet. In particular, could you go into more detail on how they attacked you? This is still quite vague:
How did they trick you? What were the red flags in retrospect?
How did they take over npm credentials? Didn't you have mandatory 2FA? Npm claims that all big packages have mandatory 2FA enabled. How did they circumvent that?
DanielRuf commentedon Apr 3, 2026
As far as I read in the original thread, they had an infostealer on their computer. Some company asked to work together and in the end it was one of the attackers posing as some other company trcking the maintainer into installing software.
Well, even the lastest of my followers seem to be such sock puppet accounts which try to create some fake identity with a huge amount of fake GitHub activity and then probably use that to trick others into beliebing to be some professional developer from some big company.
Currently there are also many job offers, where they ask you to install specific software as part of the job interview.
feross commentedon Apr 3, 2026
Thanks for the thorough post-mortem, Jason. Writing one of these is never easy, and the transparency here is exactly what the ecosystem needs.
A few things worth highlighting for others reading this:
The response was fast. ~3 hours from publish to removal is a good outcome given the constraints. @DigitalBrainJS in particular deserves recognition for acting decisively.
For maintainers of high-download packages, this incident reinforces a few things we'd recommend:
We detected the malicious
axios@1.14.1
andaxios@0.30.4
versions within minutes of publication and blocked it for users with the AI Detected Potential Malware alert enabled. Thanks for sharing our analysis.This kind of targeted social engineering against individual maintainers is the new normal. It's not a reflection on Jason or the axios team -- these campaigns are sophisticated and persistent. We're seeing them across the ecosystem and they're only accelerating.
Wishing you and the team the best as you work through the remaining security work here. The npm ecosystem is better for having maintainers who respond like this.
browner12 commentedon Apr 3, 2026
Remember to include your appropriate lock file in the
grep
command, as the current list is not exhaustive. For example,or maybe even better, just check all lock files
jasonsaayman commentedon Apr 3, 2026
to answer the NPM question. i have been told that once the RAT is on your machine they have full unilateral control of everything on your machine (you can google more about this). i therefore presume they could do anything once they have that. and yes i did have 2fa enabled on my account.
voxpelli commentedon Apr 3, 2026
I had a similar incident a few weeks back where someone invited me to a podcast a week later and then invited me into a group with others who would be interviewed in the same podcast episode and then got social media images and preparatory interview questions only to then when we were about to record the podcast they faked a connection issue on a fake version of a streaming website to try to get me to install a non-notarized native app on my Mac (which I later identified as having an info stealer).
Thankfully I was paranoid and didn’t run it, but it’s creepy how they target you, no matter if they are real people or possibly AI. (When it became clear that I wouldn’t run the app and we had chatted back and forth on website and chat app they made one final desperate attempt and tried to get me to run a curl command that would download and run something, then when I refused they went dark and deleted all conversations)
My guess is that they wanted access to Mocha or such.
bcomnes commentedon Apr 3, 2026
@jasonsaayman It would be helpful if you are willing, to share more of the social engineering playbook that they hit you with. Often its re-used even if its highly targeted at an individual.
By sharing more of the social engineering details you can help damage any construct infrastructure they used, strategies and tools used, and generally help people in the future with pattern recognition when they are being targeted.
ahmadnassri commentedon Apr 3, 2026
thanks for the write up @jasonsaayman 👏
beyond the advise listed, worth highlighting for folks:
npx
invocations produce a non-deterministic depedncy resolution at run-time, no package-lock trace. (even if you're not using@latest
)npx
in your CI / MCP with a package that directly or indirectly uses axios with semver range that could have resolved tov1.14.1
/v.0.30.4
during the ~3 hour window, you have likely downloadedplain-crypto-js
npx <package>@latest
npx
call hardening with pre-install + lock file generation + using--no --offline
jasonsaayman commentedon Apr 3, 2026
@bcomnes yeah sure. i understand and will share how they do the attack.
so the attack vector mimics what google has documented here: https://cloud.google.com/blog/topics/threat-intelligence/unc1069-targets-cryptocurrency-ai-social-engineering
they tailored this process specifically to me by doing the following:
bcomnes commentedon Apr 3, 2026
@jasonsaayman thank you!
If there are specific personas/accounts/contacts that are still active that were used in the attack, my suggestion would be to archive as much as possible and then publicly identify the personas/constructs, even if its a construct of a real person (clarify the attacker != the person used) otherwise the attacker can continue to use the account as long as they think they can derive value from it.
I don't know what kind of constraints you are under though so if you do not I assume you have good reason not to share.
52 remaining items
shaanmajid commentedon Apr 4, 2026
@sgccdev
OIDC was already in use for v1 releases (see #10636 (comment)).
The v1 release workflow was cleaned up a bit in #10619 and OIDC was added for v0 releases in #10639. OIDC / Trusted Publishing would not have prevented this attack though -- there likely were not any long-lived tokens at play. See more information in my comment above.
It was; see @jasonsaayman's comments above.
This would not have prevented the compromise. Any checks like this would have to be in CI; the attacker leveraged the RAT on the maintainer's machine to publish locally via
npm publish
.Once the maintainer's machine was compromised, nothing axios did realistically could have prevented this except a hardware FIDO2 2FA -- but even that is vulnerable to session hijacking via cookie theft, as @tayvano and others have mentioned.
IMO the root cause of this attack is on npmjs as a registry not providing more secure options for maintainers to restrict local/manual publishing. Staged publishing will hopefully remedy a lot of this -- but there's still more to be done.
shaanmajid commentedon Apr 4, 2026
@DigitalBrainJS
npmjs is working on something similar to what you're describing here: see npm to Implement Staged Publishing After Turbulent Shift Off Classic Tokens
dark-swordsman commentedon Apr 4, 2026
Just if I can add, as a comment about the social engineering aspect: Perhaps as a society we need a new rule.
We already have things like "don't click on suspicious links in emails" and "don't run software from an unauthorized source". I think we probably should introduce, "Don't download software when a website asks you to."
Teams runs directly in-browser. There is no real reason for any of these apps to require you to download separate software other than convenience. They can access your camera and microphone through the browser itself, allow notifications to be displayed on your desktop, and can even access COM ports or open desktop programs (I use this sometimes to update my DIY VR trackers). The browser's permissions system explicitly prevents this type of stuff from happening.
I mean really, so many systems these days require very explicit permission from software before that software can do anything. We should trend towards this model more and more, especially with desktop computers.
dkoo761 commentedon Apr 4, 2026
Grepping this didn't work for me:
axios@(1\.14\.1|0\.30\.4)|plain-crypto-js
In my package-lock.json, the syntax pattern is
axios-x.x.x
notaxios@x.x.x
.So following the commands in the other links above from StepSecurity etc, I used this:
axios.*(1\.14\.1|0\.30\.4)|plain-crypto-js
TrySound commentedon Apr 4, 2026
@DanielRuf actually it was the same Joan Alaverda from OpenFort. He contacted me from linkedin account and asked to move to telegram. Later I found telegram group of openfort with the team and supposedly actual Joan Alaverda who promised me to change his passwords.
After reading socket.dev article I'm not so sure it wasn't coverup.
DanielRuf commentedon Apr 4, 2026
@TrySound well, I already had cases where the threat actors replied via email and tried to sound like the person who they compromised. You can't be sure if and how much control they (nationstate actors) have over the digital communication channels and how much they compromised.
In cases like this we just called them via classic telephone or had them come into the office and meet them in person. Worst, when they take control of a whole M365 account so teams and email are controlled by them. (In my case it was a different nationstate actor according to reports by Mandiant / Google and others, but just providing some hints, how deep they are often in networks / infrastructure and companies).
These are not your everyday phishers and hackers.
Benjamin-Dobell commentedon Apr 4, 2026
I'm not sure if these attacks are always personalized, but the attackers at the very least try to apply them where they make sense. This is me detecting an attempted hack:
The account that I'm talking to here is that of a genuine acquaintance; he was already compromised. He and I both work in (the intersection of) gaming and based on his role, he absolutely would have people sending him games to try. The reason this was obvious to me, but not him, is because he wouldn't be sending other people games to try. The game marketing itself also looked a bit mediocre, and purely based on what I know of him, I'd expect better.
I'm not sure if this was a general attack making the rounds at the time, or whether they specifically targeted him. However, as a successful founder, he would have been a reasonably high value target.
So not just MS Teams. This stuff happens everywhere. Be careful folks!
