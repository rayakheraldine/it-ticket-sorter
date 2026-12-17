# Labelling guide

## Categories
| Category | Definition (1 line) | Example | NOT this |
|---|---|---|---|
| Access & Accounts | login, passwords, MFA, permissions, new-user setup | "Locked out after 3 wrong passwords" | can't reach the login page at all → Network |
| Hardware | physical devices: laptop, monitor, printer, peripherals| "Laptop won't turn on"| slow because of an app → Software|
| Network & VPN | wifi, VPN, connectivity, DNS|"VPN disconnects every 10 min"| one website down → Software|
| Software & Apps |install, crash, bugs, licences for business apps |"Excel crashes on open" |Outlook/Teams → Email & Collab |
| Email & Collaboration |Outlook, Teams, calendars, shared drives |"Can't see shared calendar" |phishing email → Security |
| Security |phishing, malware, lost device, suspicious activity |"Clicked a link, now asked for my password" |forgot password → Access |
| Needs Info         |  no technical signal at all                                                   | "help, it doesn't work"                                           | laptop screen doesn't work→hardware                         |
| Not IT                   | not it related issues                                                                              | "the coffee machine is broken"                                                                  | the network cable is damaged→Hardware                                                             |

## Priority
Decide by impact (how many people) and workaround (can they keep working?).
- **P1:** many users blocked with no workaround (e.g. office-wide VPN outage), or any active security incident.
- **VIP rule:** if the requester is marked VIP, raise priority by one level (never above P1).
- **Deadline rule:** hard deadline today or tomorrow: raise one level
- **P2:** one user fully blocked with no workaround, or a security risk with no sign of active harm (e.g. stolen laptop).
- **P3:** degraded, or a workaround exists (e.g. printer down, another printer available). Also the default for Needs info.
- **P4:** requests and questions, not IT related (new software, how-to).



## Routing
| Category | Team |
|---|---|
| Access & Accounts | Identity team |
|Hardware|Desktop Support|
|Network & VPN|NetOps|
|Software & Apps|App Support|
| Email & Collaboration              | App Support          |
|Security|SecOps|
|Needs Info| Triage|
| Not IT         | Referral      |

## Tie-break rules
1. Security beats every other category.
2. A new install or a clicked email link just before a failure counts as possible malware.
3. Label the root cause, not the symptom: "Teams is slow and wifi keeps dropping" → Network & VPN.
4. One ticket gets one category. If it has two unrelated issues:
   a. Network beats apps (network problems cause other failures and affect more people).
   b. Otherwise, pick the issue that blocks the user most.
5. Needs info only when there is no technical signal at all ("help, it doesn't work").
6. Only a stated deadline of today or tomorrow counts.
7. The word "urgent" on its own isn't a deadline.
8. Category and priority are decided separately. The category follows rule 4, but the priority follows the most severe issue in the ticket. Example: "VPN drops and also Excel won't open" → Network & VPN, P2 (Excel fully blocks the user).
