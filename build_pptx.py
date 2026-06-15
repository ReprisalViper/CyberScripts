"""
Salt Typhoon Mid-Semester Presentation — PowerPoint with speaker notes.
"""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt
import pptx.oxml.ns as nsmap
from lxml import etree
import copy

OUT = '/home/user/CyberScripts/SaltTyphoon_Presentation.pptx'
IMG = '/home/user/CyberScripts/salt_typhoon_threat_model_figure1.png'

# ── colour palette ────────────────────────────────────────────────────────────
DARK_NAVY  = RGBColor(0x0A, 0x0A, 0x3A)
MID_BLUE   = RGBColor(0x11, 0x55, 0xCC)
ACCENT_RED = RGBColor(0xCC, 0x22, 0x00)
ACCENT_GRN = RGBColor(0x1E, 0x7A, 0x1E)
WHITE      = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT_GRAY = RGBColor(0xF0, 0xF4, 0xFF)
MID_GRAY   = RGBColor(0x55, 0x55, 0x55)
GOLD       = RGBColor(0xCC, 0x99, 0x00)

prs = Presentation()
prs.slide_width  = Inches(13.33)
prs.slide_height = Inches(7.5)

BLANK = prs.slide_layouts[6]   # truly blank layout

# ── helpers ───────────────────────────────────────────────────────────────────

def add_rect(slide, l, t, w, h, fill=None, line_color=None, line_width=Pt(0)):
    shape = slide.shapes.add_shape(1, Inches(l), Inches(t), Inches(w), Inches(h))
    shape.line.width = line_width
    if fill:
        shape.fill.solid()
        shape.fill.fore_color.rgb = fill
    else:
        shape.fill.background()
    if line_color:
        shape.line.color.rgb = line_color
        shape.line.width = line_width if line_width else Pt(1)
    else:
        shape.line.fill.background()
    return shape


def txb(slide, text, l, t, w, h, size=18, bold=False, color=DARK_NAVY,
        align=PP_ALIGN.LEFT, italic=False, wrap=True):
    box = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    box.word_wrap = wrap
    tf = box.text_frame
    tf.word_wrap = wrap
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    return box


def add_notes(slide, text):
    notes_slide = slide.notes_slide
    tf = notes_slide.notes_text_frame
    tf.text = text


def slide_header(slide, title, subtitle=''):
    """Standard navy header bar + title."""
    add_rect(slide, 0, 0, 13.33, 1.2, fill=DARK_NAVY)
    txb(slide, title, 0.25, 0.1, 12.5, 0.8,
        size=26, bold=True, color=WHITE, align=PP_ALIGN.LEFT)
    if subtitle:
        txb(slide, subtitle, 0.25, 0.85, 12.5, 0.4,
            size=13, bold=False, color=RGBColor(0xAA, 0xCC, 0xFF),
            align=PP_ALIGN.LEFT)
    # Bottom accent bar
    add_rect(slide, 0, 7.25, 13.33, 0.25, fill=MID_BLUE)


def bullet_block(slide, items, l, t, w, h, size=16, color=DARK_NAVY,
                 bullet_color=MID_BLUE, indent=0):
    """Multi-bullet text block with coloured bullet dots."""
    box = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    box.word_wrap = True
    tf = box.text_frame
    tf.word_wrap = True
    first = True
    for item in items:
        if first:
            p = tf.paragraphs[0]
            first = False
        else:
            p = tf.add_paragraph()
        p.level = indent
        run = p.add_run()
        bullet = '  •  ' if indent == 0 else '      ‒  '
        run.text = bullet + item
        run.font.size = Pt(size)
        run.font.color.rgb = color
        run.font.bold = False


def label_value_rows(slide, rows, l, t, col_w, row_h=0.42, size=14,
                     hdr_fill=DARK_NAVY, row_fills=None):
    """N-column table rendered as coloured rectangles. col_w is a list of widths."""
    ncols = len(col_w)
    # Header row
    x = l
    for c in range(ncols):
        add_rect(slide, x, t, col_w[c], row_h, fill=hdr_fill)
        txb(slide, rows[0][c], x+0.05, t+0.04, col_w[c]-0.1, row_h,
            size=size, bold=True, color=WHITE)
        x += col_w[c]
    # Data rows
    for i, row in enumerate(rows[1:]):
        fill = row_fills[i % len(row_fills)] if row_fills else (LIGHT_GRAY if i%2==0 else WHITE)
        y = t + row_h*(i+1)
        x = l
        for c in range(ncols):
            add_rect(slide, x, y, col_w[c], row_h, fill=fill,
                     line_color=RGBColor(0xCC,0xCC,0xCC), line_width=Pt(0.5))
            cell_color = DARK_NAVY if c == 0 else MID_GRAY
            txb(slide, row[c], x+0.08, y+0.05, col_w[c]-0.15, row_h-0.08,
                size=size-1, color=cell_color)
            x += col_w[c]


# ════════════════════════════════════════════════════════════════════════════
# SLIDE 1 — TITLE
# ════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
add_rect(s, 0, 0, 13.33, 7.5, fill=DARK_NAVY)
add_rect(s, 0, 3.2, 13.33, 0.08, fill=ACCENT_RED)
add_rect(s, 0, 6.9, 13.33, 0.6, fill=MID_BLUE)

txb(s, '🌊  SALT TYPHOON', 0.5, 0.8, 12, 1.2,
    size=44, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
txb(s, 'End-to-End Analysis of the Telecommunications Campaign', 0.5, 1.9, 12, 0.7,
    size=20, bold=False, color=RGBColor(0xAA,0xCC,0xFF), align=PP_ALIGN.CENTER)
txb(s, 'CVE-2023-20198  ·  CVE-2023-20273  ·  Cisco IOS XE Web UI', 0.5, 2.55, 12, 0.55,
    size=15, italic=True, color=RGBColor(0xFF,0x88,0x88), align=PP_ALIGN.CENTER)
txb(s, 'Yashdeep Sandhu  ·  Yugveer Sidhu', 0.5, 3.55, 12, 0.55,
    size=18, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
txb(s, 'Advanced Topics in Cybersecurity  —  Mid-Semester Progress Report', 0.5, 4.1, 12, 0.55,
    size=14, color=RGBColor(0xAA,0xCC,0xFF), align=PP_ALIGN.CENTER)
txb(s, 'MITRE ATT&CK  ·  STRIDE  ·  CVSS v4.0', 0.5, 4.65, 12, 0.5,
    size=13, italic=True, color=RGBColor(0x88,0xAA,0xDD), align=PP_ALIGN.CENTER)

add_notes(s, """SPEAKER NOTES — Slide 1: Title

Good [morning/afternoon], everyone. I'm [Yugveer / Yashdeep], and together we've spent the last several weeks doing a deep-dive into Salt Typhoon — one of the most strategically significant cyber-espionage campaigns ever attributed to a nation-state actor.

What makes this different from a typical data breach is the target: not customer records sitting in a database, but the actual communications backbone of major U.S. carriers — the routers that carry your phone calls, your texts, your metadata — and ultimately the court-ordered wiretap systems that law enforcement relies on.

Today we'll cover what happened, how it happened at a technical level, our STRIDE threat model, the root cause, and the CVSS v4.0 severity calculation. Let's get into it.""")

# ════════════════════════════════════════════════════════════════════════════
# SLIDE 2 — WHO IS SALT TYPHOON?
# ════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
add_rect(s, 0, 7.25, 13.33, 0.25, fill=MID_BLUE)
slide_header(s, 'Who Is Salt Typhoon?', 'PRC State-Sponsored Threat Actor')

# Left column: alias box
add_rect(s, 0.3, 1.4, 3.8, 3.6, fill=RGBColor(0xE8,0xF0,0xFF),
         line_color=MID_BLUE, line_width=Pt(1.5))
txb(s, 'ALSO TRACKED AS', 0.4, 1.5, 3.6, 0.45,
    size=11, bold=True, color=MID_BLUE)
for i, alias in enumerate(['RedMike', 'GhostEmperor', 'OPERATOR PANDA', 'UNC5807']):
    txb(s, alias, 0.5, 1.95 + i*0.72, 3.5, 0.6,
        size=17, bold=True, color=DARK_NAVY)

# Right column: bullets
bullet_block(s, [
    'PRC state-sponsored espionage — assessed active since 2019–2021',
    'Target: U.S. telecom backbone routers (PE/CE), not customer databases',
    '~80 countries affected; 600+ organisations notified of interest',
    'Named victims: Verizon, AT&T, Lumen Technologies',
    'FBI & CISA public attribution: Fall 2024',
    'Joint advisory AA25-239A issued 27 August 2025 (FBI/NSA/CISA + 12 partner nations)',
], 4.4, 1.4, 8.6, 5.0, size=15)

# Strategic callout box
add_rect(s, 0.3, 5.3, 12.6, 1.5, fill=RGBColor(0xFF,0xF0,0xE8),
         line_color=ACCENT_RED, line_width=Pt(2))
txb(s, '⚠  Strategic Significance', 0.5, 5.35, 12, 0.45, size=13, bold=True, color=ACCENT_RED)
txb(s, 'The actors reached lawful-intercept (court-ordered wiretap) systems — effectively surveilling '
       'the U.S. surveillance apparatus. National-security-grade impact.', 0.5, 5.75, 12.2, 0.95,
    size=14, color=DARK_NAVY)

add_notes(s, """SPEAKER NOTES — Slide 2: Who Is Salt Typhoon?

Salt Typhoon is tracked under several names across different threat-intelligence vendors — RedMike at Recorded Future, GhostEmperor in some older reporting, OPERATOR PANDA and UNC5807 elsewhere. For our purposes it's the same cluster of activity.

The key thing to understand upfront is intent. This is not financially motivated. The actors did not want credit card numbers. They wanted persistent, undetected control of the routers themselves — the infrastructure that carries everything — so they could silently intercept communications at the carrier level.

And they succeeded. Verizon, AT&T, Lumen — major U.S. carriers were compromised. But the detail that elevates this beyond a standard espionage campaign is that they reached the lawful-intercept systems — the court-ordered wiretap infrastructure. They were watching who law enforcement was watching. That is the strategic crown jewel of this operation.""")

# ════════════════════════════════════════════════════════════════════════════
# SLIDE 3 — THE ATTACK VECTOR: CVE CHAIN
# ════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
slide_header(s, 'The Attack Vector', 'Chained CVE Exploitation on Cisco IOS XE Web UI')

# Step boxes
steps = [
    ('STEP 1', 'CVE-2023-20198', 'CVSS 10.0 Critical',
     'Web UI exposed to internet.\nCrafted HTTP/S request creates\npriv-15 local account.\nNo auth. No user interaction.',
     ACCENT_RED),
    ('STEP 2', 'CVE-2023-20273', 'CVSS 7.2 High',
     'Authenticated as new account.\nCommand injection via second\nWeb UI component.\nEscalates to root, writes implant.',
     RGBColor(0xCC,0x55,0x00)),
    ('STEP 3', 'Post-Exploitation', 'MITRE ATT&CK T1048 / T1601',
     'GRE tunnel to attacker C2.\nACL modified to whitelist IPs.\nTACACS+/RADIUS abused.\nLogs cleared for repudiation.',
     MID_BLUE),
]

for i, (step, cve, cvss, body, color) in enumerate(steps):
    x = 0.3 + i * 4.35
    add_rect(s, x, 1.4, 4.0, 0.55, fill=color)
    txb(s, f'{step}  ·  {cve}', x+0.1, 1.42, 3.8, 0.5,
        size=14, bold=True, color=WHITE)
    add_rect(s, x, 1.95, 4.0, 3.8,
             fill=RGBColor(0xF5,0xF8,0xFF) if color != ACCENT_RED else RGBColor(0xFF,0xF0,0xF0),
             line_color=color, line_width=Pt(1.5))
    txb(s, cvss, x+0.1, 2.0, 3.8, 0.4, size=11, bold=True, color=color)
    txb(s, body, x+0.1, 2.4, 3.8, 3.2, size=14, color=DARK_NAVY)

# Arrow between step 1 and 2
txb(s, '→', 4.32, 3.05, 0.35, 0.5, size=28, bold=True, color=ACCENT_RED, align=PP_ALIGN.CENTER)
txb(s, '→', 8.67, 3.05, 0.35, 0.5, size=28, bold=True, color=ACCENT_RED, align=PP_ALIGN.CENTER)

# Secondary CVE note
add_rect(s, 0.3, 5.9, 12.6, 1.1, fill=RGBColor(0xF0,0xF8,0xFF),
         line_color=MID_BLUE, line_width=Pt(1))
txb(s, 'Also in the campaign: CVE-2018-0171 (Cisco Smart Install, 7 years old, CVSS 9.8)  ·  '
       'Ivanti Connect Secure CVE-2024-21887 + CVE-2023-46805  ·  '
       'Palo Alto PAN-OS CVE-2024-3400\n'
       '→ Pattern: edge-device management planes left internet-exposed + slow patch adoption',
    0.5, 5.95, 12.2, 1.0, size=12, color=MID_GRAY)

add_notes(s, """SPEAKER NOTES — Slide 3: The Attack Vector

The initial access path is a two-step CVE chain, and both steps target the same Cisco IOS XE Web UI — the browser-based management interface that administrators use to configure routers.

Step one is CVE-2023-20198, which has a CVSS base score of 10.0 — the maximum. An attacker on the internet sends a single crafted HTTP or HTTPS request to the Web UI. No credentials required, no user needs to click anything. The result: a new local account with privilege level 15, which is full administrative control on Cisco devices.

Step two uses that freshly created account. CVE-2023-20273 is a command injection flaw in a different Web UI component. Authenticated as the newly created admin account, the attacker injects OS commands that run as root, allowing them to write a malicious implant to the file system.

From root, everything else follows: GRE tunnels back to attacker-controlled infrastructure, ACL modifications to whitelist their IPs, abuse of the TACACS+ and RADIUS authentication flows, and log clearing to cover their tracks.

And this is not the only vulnerability they used. The campaign also leveraged a seven-year-old Smart Install flaw — CVE-2018-0171 — and separately chained Ivanti and Palo Alto edge CVEs in the broader advisory. The pattern is consistent: internet-exposed management interfaces, slow patching, outside EDR visibility.""")

# ════════════════════════════════════════════════════════════════════════════
# SLIDE 4 — THREAT MODEL DIAGRAM (FIGURE 1)
# ════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
slide_header(s, 'Threat Model — Figure 1 (STRIDE DFD)',
             'OWASP Threat Dragon / MS TMT Style  ·  4 Trust Boundaries  ·  11 DFD Elements')

s.shapes.add_picture(IMG, Inches(0.25), Inches(1.3), width=Inches(12.8))

add_notes(s, """SPEAKER NOTES — Slide 4: Threat Model Diagram

This is our STRIDE data-flow diagram for the Salt Typhoon scenario. Let me walk you through the key zones.

The outer dashed red rectangle is the Internet trust boundary — this is where the Salt Typhoon operator sits, along with the attacker's C2 infrastructure on the far right. The blue dashed rectangle is the Management Plane — specifically the IOS XE Web UI. That boundary should never be reachable from the internet. Crossing it is the root enabling condition for this entire attack.

Inside the green Forwarding and Data Plane zone we have the Router OS itself, the AAA service handling TACACS+ and RADIUS, and the data stores — running config, subscriber CDRs, and syslog. The orange dashed inner zone is the Lawful-Intercept enclave — the most sensitive area, containing the LI mediation process and the LI target list, which is the crown-jewel asset marked with a star.

The red arrows trace the attack path: crafted HTTP exploit hits the Web UI, command injection drops the implant onto the Router OS, from there a GRE tunnel is established to the C2, subscriber traffic is intercepted, and the actor pivots laterally into the LI enclave. The STRIDE badges on each element tell you which threat categories apply — the Router OS has all six because once you have root there, you own everything.

[Pause — point to specific elements on screen if presenting live.]""")

# ════════════════════════════════════════════════════════════════════════════
# SLIDE 5 — STRIDE ANALYSIS
# ════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
slide_header(s, 'STRIDE Threat Analysis', 'Mapped to Salt Typhoon Evidence')

stride_data = [
    ('Category', 'Threat in This Attack', 'Evidence / MITRE'),
    ('S  Spoofing', 'Creates priv-15 account; impersonates admin; steals TACACS+/RADIUS creds',
     'CVE-2023-20198 auth bypass; T1556 (Modify Auth)'),
    ('T  Tampering', 'Implant written to device; running-config, ACLs, auth flows modified',
     'CVE-2023-20273 cmd injection; T1601 (Modify System Image)'),
    ('R  Repudiation', 'Logs cleared/altered; legitimate accounts used; dwell time months–years',
     'CISA: could not confirm full eviction; T1070 (Indicator Removal)'),
    ('I  Information\n   Disclosure', 'Subscriber CDRs, device secrets, LI target list exfiltrated',
     'Primary campaign objective; T1048 (Exfiltration over alt protocol)'),
    ('D  Denial of\n   Service', 'Root on backbone PE/CE routers = latent disruption capability',
     'Not observed goal; feasible given total device control'),
    ('E  Elevation of\n   Privilege', 'Unauthenticated → priv-15 → root. No interaction needed.',
     'CVE chain: CVSS 10.0 initial flaw; enables all other threats'),
]
label_value_rows(s, stride_data, l=0.25, t=1.35,
                 col_w=[2.6, 5.55, 4.85], row_h=0.88,
                 row_fills=[LIGHT_GRAY, WHITE])

add_notes(s, """SPEAKER NOTES — Slide 5: STRIDE Analysis

Let me go through each STRIDE category briefly.

Spoofing — The attacker creates a brand-new administrator account on the device. From that point, every action they take looks like a legitimate admin. They also steal TACACS+ and RADIUS credentials for persistence.

Tampering — The command injection writes a malicious implant to the file system, and the running configuration is modified to whitelist attacker IPs and create GRE tunnels.

Repudiation — Syslog entries are cleared or altered. Because the actor uses legitimate-looking accounts, there's minimal anomalous behaviour to detect. CISA has stated publicly that they cannot confirm the adversary was fully evicted from some networks.

Information Disclosure — This is the primary campaign objective. Subscriber voice and text metadata, call-detail records, device secrets, and most critically the lawful-intercept target lists are all exfiltrated over attacker-created encrypted tunnels.

Denial of Service — Not the observed goal, but having root on backbone routers provides a latent capability to disrupt communications at a national scale. The threat is real even if it wasn't exercised.

Elevation of Privilege — This is the enabler of everything else. An unauthenticated, network-reachable path to root with no user interaction. Without this chain, none of the other categories are reachable.""")

# ════════════════════════════════════════════════════════════════════════════
# SLIDE 6 — MOST CRITICAL RISKS
# ════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
slide_header(s, 'Most Critical Risks', 'Ranked by Impact and Strategic Significance')

risks = [
    ('#1', 'Information Disclosure', ACCENT_RED,
     'LI target lists + subscriber CDRs exfiltrated',
     ['National-security-grade impact — exposes who law enforcement is monitoring',
      'Effectively irreversible once data leaves the network',
      'Compromises the very systems designed to be most protected']),
    ('#2', 'Elevation of Privilege', RGBColor(0xCC,0x55,0x00),
     'CVE-2023-20198 → CVE-2023-20273 chain',
     ['Unauthenticated, network-reachable, no-interaction path to root',
      'CVSS 10.0 — turns an exposed management page into total device ownership',
      'Enabling root cause: without this, no other threat is reachable']),
    ('#3', 'Persistence & Repudiation', MID_BLUE,
     'Implant + GRE tunnels + log tampering',
     ['Multi-month to multi-year dwell time in confirmed cases',
      'Defenders unable to confirm full eviction (CISA statement)',
      'One-time breach converted into durable strategic access']),
]

for i, (rank, title, color, subtitle, bullets) in enumerate(risks):
    y = 1.4 + i * 1.95
    add_rect(s, 0.25, y, 0.9, 1.7, fill=color)
    txb(s, rank, 0.25, y+0.5, 0.9, 0.7, size=22, bold=True, color=WHITE,
        align=PP_ALIGN.CENTER)
    add_rect(s, 1.2, y, 11.9, 1.7,
             fill=RGBColor(0xF8,0xF8,0xFF),
             line_color=color, line_width=Pt(1.5))
    txb(s, title, 1.35, y+0.07, 8, 0.45, size=16, bold=True, color=color)
    txb(s, subtitle, 1.35, y+0.48, 10, 0.35, size=12, italic=True, color=MID_GRAY)
    for j, b in enumerate(bullets):
        txb(s, f'  •  {b}', 1.35, y+0.82+j*0.28, 11.6, 0.32, size=12, color=DARK_NAVY)

add_notes(s, """SPEAKER NOTES — Slide 6: Most Critical Risks

We identified three most critical risks, ordered by strategic impact.

Number one is Information Disclosure — specifically of the lawful-intercept target list. This is the primary objective of the entire campaign. The impact is effectively irreversible: once that list is in the hands of a foreign intelligence service, you cannot un-exfiltrate it. And the strategic consequence is that a foreign government now knows which individuals U.S. law enforcement is monitoring under court orders.

Number two is the Elevation of Privilege chain. This is the technical root cause that makes everything else possible. A CVSS 10.0 flaw that requires no credentials and no user interaction is as bad as it gets from a vulnerability standpoint. Every downstream threat — the implant, the tunnels, the LI pivot — all require this to work.

Number three is Persistence and Repudiation. The combination of a persistent implant, encrypted GRE tunnels for ongoing access, and deliberate log manipulation produced dwell times measured in months to years. CISA was explicit that they could not confirm adversary eviction from some networks. That means the breach may still be ongoing in some cases.""")

# ════════════════════════════════════════════════════════════════════════════
# SLIDE 7 — ROOT CAUSE HYPOTHESIS
# ════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
slide_header(s, 'Root-Cause Hypothesis', 'Systemic, Not a Single Bug')

# CVE table
cve_rows = [
    ('CVE', 'Weakness (CWE)', 'CVSS v3.1'),
    ('CVE-2023-20198', 'CWE-420 · Missing auth for critical function', '10.0 Critical'),
    ('CVE-2023-20273', 'CWE-78 · OS Command Injection', '7.2 High'),
    ('CVE-2018-0171', 'CWE-787 · Out-of-bounds Write (Smart Install)', '9.8 Critical'),
]
label_value_rows(s, cve_rows, l=0.25, t=1.4, col_w=[4.3, 5.7, 2.6], row_h=0.52,
                 row_fills=[LIGHT_GRAY, WHITE])

# Systemic hypothesis box
add_rect(s, 0.25, 3.7, 12.8, 2.4, fill=RGBColor(0xE8,0xF4,0xE8),
         line_color=ACCENT_GRN, line_width=Pt(2))
txb(s, 'Systemic Root Cause', 0.45, 3.75, 12, 0.45,
    size=15, bold=True, color=ACCENT_GRN)
bullet_block(s, [
    'Management planes (Web UI, Smart Install, VPN portals) left internet-accessible — violating network segmentation principles',
    'Slow patch adoption on network-edge hardware: CVE-2018-0171 was 7 years old at time of exploitation',
    'Network routers sit outside EDR / endpoint telemetry — detection relied on network signatures (Snort) and NDR, not on-device agents',
    'A single coding flaw is fixable; systemic exposure + slow patching is an architectural problem requiring a policy response',
], 0.35, 4.2, 12.6, 1.8, size=13, color=DARK_NAVY)

add_rect(s, 0.25, 6.3, 12.8, 0.75, fill=RGBColor(0xFF,0xF0,0xE8),
         line_color=ACCENT_RED, line_width=Pt(1))
txb(s, 'To refine for final report: quantify the patch-gap window across affected vendors and map '
       'structural detection gaps to MITRE ATT&CK detection coverage.',
    0.4, 6.35, 12.5, 0.65, size=12, italic=True, color=DARK_NAVY)

add_notes(s, """SPEAKER NOTES — Slide 7: Root-Cause Hypothesis

Looking at the three primary CVEs, we see a range of underlying weaknesses: missing authentication for a critical function, OS command injection, and out-of-bounds write. Each is different at the code level.

But our hypothesis is that the actual root cause is systemic, not individual. Three factors compound to create this situation.

First: management planes were reachable from the internet. The IOS XE Web UI was never supposed to be internet-facing. Neither was Smart Install. These services existed for internal management, but in practice, thousands of devices had them exposed — Recorded Future found over 12,000 internet-facing IOS XE devices in their scans.

Second: patch adoption for network hardware is slow. CVE-2018-0171 was disclosed in 2018, given a CVSS of 9.8, and was still being actively exploited in 2024 and 2025 — seven years later. This is a known problem in operational technology and network infrastructure environments where patching means downtime.

Third: these devices are invisible to endpoint security tools. EDR agents run on servers and workstations. They do not run on routers. The only visibility organisations had was through network-level detection — Snort signatures, NetFlow analysis, NDR platforms. Many organisations lacked even that.

For the final report, we plan to quantify the patch-gap window and map the detection gap more precisely to ATT&CK coverage.""")

# ════════════════════════════════════════════════════════════════════════════
# SLIDE 8 — CVSS v4.0 DEEP DIVE
# ════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
slide_header(s, 'CVSS v4.0 Severity — CVE-2023-20198',
             'Evidence-Derived Base Score  ·  CVSS:4.0/AV:N/AC:L/AT:N/PR:N/UI:N/VC:H/VI:H/VA:H/SC:N/SI:N/SA:N')

# Score badge
add_rect(s, 0.25, 1.38, 2.6, 2.0, fill=ACCENT_RED)
txb(s, '9.3', 0.25, 1.45, 2.6, 1.2, size=54, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
txb(s, 'CRITICAL', 0.25, 2.6, 2.6, 0.55, size=17, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
txb(s, 'CVSS v4.0 Base', 0.25, 3.1, 2.6, 0.35, size=11, color=RGBColor(0xFF,0xCC,0xCC),
    align=PP_ALIGN.CENTER)

# Metric table
metric_rows = [
    ('Metric', 'Value', 'Justification'),
    ('Attack Vector (AV)', 'Network (N)', '1,000+ internet-facing devices; exploited remotely'),
    ('Attack Complexity (AC)', 'Low (L)', 'Single crafted HTTP request; 80+ public PoCs'),
    ('Attack Requirements (AT)', 'None (N)', 'No preconditions beyond Web UI being reachable'),
    ('Privileges Required (PR)', 'None (N)', 'Authentication entirely bypassed by the flaw'),
    ('User Interaction (UI)', 'None (N)', 'Fully automatable; zero victim interaction'),
    ('Vuln. Confidentiality (VC)', 'High (H)', 'Priv-15/root exposes all config, secrets, traffic'),
    ('Vuln. Integrity (VI)', 'High (H)', 'Attacker rewrites config and installs implant'),
    ('Vuln. Availability (VA)', 'High (H)', 'Full control permits device disruption'),
    ('Subsequent C/I/A (SC/SI/SA)', 'None (N)', 'Base scope = vulnerable component only'),
]
label_value_rows(s, metric_rows, l=3.1, t=1.38, col_w=[3.1, 1.8, 5.9], row_h=0.48,
                 row_fills=[LIGHT_GRAY, WHITE])

# v3.1 vs v4.0 discussion
add_rect(s, 0.25, 5.6, 12.8, 1.4, fill=RGBColor(0xF0,0xF8,0xFF),
         line_color=MID_BLUE, line_width=Pt(1.5))
txb(s, 'v3.1 vs v4.0 Discussion', 0.45, 5.65, 12, 0.4, size=13, bold=True, color=MID_BLUE)
txb(s, 'v3.1 scored 10.0 using Scope = Changed to capture downstream impact.  '
       'CVSS v4.0 replaces Scope with Subsequent-System metrics (SC/SI/SA).  '
       'If downstream telecom-network and LI enclave compromise are credited as Subsequent-System High, '
       'the v4.0 score climbs back toward 10.0 — illustrating how the standard\'s evolution reshapes '
       'severity narratives for network-edge devices.',
    0.45, 6.05, 12.5, 0.9, size=12, color=DARK_NAVY)

add_notes(s, """SPEAKER NOTES — Slide 8: CVSS v4.0

The presentation rubric requires a CVSS v4.0 base-score calculation derived from evidence, not just copied from NVD. Here's our analysis.

Every single base metric falls to the worst possible value. Network attack vector — exploited remotely over the internet. Low complexity — a single HTTP request, no special conditions. No attack requirements. No privileges needed — authentication is entirely bypassed. No user interaction — fully automatable.

For vulnerable system impact: Confidentiality High — root access exposes everything on the device. Integrity High — config and implant written. Availability High — device can be disrupted.

That gives us a base score of 9.3 — Critical — using CVSS v4.0.

Now here's an interesting discussion point for Q&A. CVSS version 3.1 scored the same flaw at 10.0, using the Scope = Changed metric to capture the fact that compromising one router lets you reach other systems. CVSS v4.0 removed Scope and replaced it with Subsequent-System C/I/A metrics. In our base score we set those to None, scoping impact to the device itself. But if you credit the downstream carrier network and LI enclave compromise as Subsequent-System High values, the v4.0 score climbs back toward 10.0. This is actually a clean illustration of how the scoring standard's evolution changes how we narrate severity for network-edge devices versus endpoint vulnerabilities.""")

# ════════════════════════════════════════════════════════════════════════════
# SLIDE 9 — ORIGINAL INSIGHTS
# ════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
slide_header(s, 'Original Insights', 'Beyond the Advisory — What the Data Shows')

insight_data = [
    ('Exploit Weaponization', ACCENT_RED, '80+',
     'public PoC/exploit entries on GitHub for CVE-2023-20198',
     'Collapses the attacker skill-floor to near zero — script-kiddie level access to a CVSS 10.0 flaw'),
    ('Wild Exploitation Scale', RGBColor(0xCC,0x55,0x00), '110',
     'malicious IPs observed by GreyNoise (Bulgaria, Brazil, Singapore)',
     'Global Cyber Alliance honeypots recorded 70M+ China-origin attempts vs. decoy telecom infra 2023–2025'),
    ('Vulnerability Propagation', ACCENT_GRN, '7 yrs',
     'CVE-2018-0171 exploited 7 years after disclosure',
     'Same Web UI weakness class recurs in later IOS XE CVEs; Ivanti + Palo Alto edge CVEs in same advisory → systemic pattern'),
    ('Detection Gap', MID_BLUE, 'EDR',
     'blind spot — routers invisible to endpoint agents',
     'Detection relied on Snort network signatures and NDR; most orgs lacked even that structural coverage'),
]

for i, (title, color, stat, stat_desc, body) in enumerate(insight_data):
    col = i % 2
    row = i // 2
    x = 0.25 + col * 6.6
    y = 1.4 + row * 2.8
    add_rect(s, x, y, 6.3, 2.6, fill=RGBColor(0xF5,0xF8,0xFF),
             line_color=color, line_width=Pt(2))
    add_rect(s, x, y, 6.3, 0.48, fill=color)
    txb(s, title, x+0.12, y+0.06, 6.0, 0.4, size=14, bold=True, color=WHITE)
    txb(s, stat, x+0.12, y+0.55, 1.8, 0.7, size=32, bold=True, color=color)
    txb(s, stat_desc, x+0.12, y+1.22, 6.0, 0.45, size=12, italic=True, color=MID_GRAY)
    txb(s, body, x+0.12, y+1.65, 6.0, 0.88, size=12, color=DARK_NAVY)

add_notes(s, """SPEAKER NOTES — Slide 9: Original Insights

These are four original observations we developed beyond what's in the advisory itself.

First: weaponization. CVE-2023-20198 has over 80 public proof-of-concept exploit entries on GitHub. That collapses the attacker skill floor to near zero. Any moderately motivated individual can download a working exploit for a CVSS 10.0 flaw and point it at an internet-exposed router. This explains the scale and speed of exploitation.

Second: actual observed exploitation at scale. GreyNoise detected approximately 110 distinct malicious IP addresses actively exploiting this CVE, originating primarily from Bulgaria, Brazil, and Singapore. And Global Cyber Alliance's honeypot network — decoy telecom infrastructure — recorded over 70 million China-origin attempts between 2023 and 2025. This is not theoretical risk; this is confirmed, massive in-the-wild exploitation.

Third: vulnerability propagation. The same Web UI weakness class that produced CVE-2023-20198 has recurred in later IOS XE authentication-bypass CVEs. And CVE-2018-0171 — a 9.8 Critical in Cisco Smart Install — was still being exploited seven years after it was patched. The broader advisory adds Ivanti and Palo Alto edge CVEs from the same actors. This is a systemic edge-device exposure problem, not an isolated bug.

Fourth: the detection gap. Network routers are outside the visibility of every major EDR platform. The only detection available was network-level: Snort signatures for the Web UI exploit, NetFlow anomaly detection, NDR. Many smaller carriers and enterprise networks did not have even that. This structural blindspot is what allowed multi-year dwell times.""")

# ════════════════════════════════════════════════════════════════════════════
# SLIDE 10 — CONCLUSION & Q&A
# ════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
add_rect(s, 0, 0, 13.33, 7.5, fill=DARK_NAVY)
add_rect(s, 0, 6.9, 13.33, 0.6, fill=ACCENT_RED)

txb(s, 'Key Takeaways', 0.5, 0.3, 12, 0.6,
    size=26, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

takeaways = [
    ('The Target', 'Carrier backbone infrastructure + LI systems — national-security grade impact'),
    ('The Path', 'CVE-2023-20198 → CVE-2023-20273: CVSS 10.0, unauthenticated, internet-reachable'),
    ('The Method', 'GRE tunnels + config tampering + log clearing → years of undetected access'),
    ('Root Cause', 'Systemic: internet-exposed mgmt planes + slow patching + EDR blind spot'),
    ('CVSS v4.0', '9.3 Critical base; climbs to ~10.0 if downstream LI impact credited'),
    ('Mitigation', 'Zero-trust mgmt access · Immediate patch cadence · NDR/network telemetry'),
]

for i, (label, text) in enumerate(takeaways):
    y = 1.1 + i * 0.85
    add_rect(s, 0.4, y, 2.8, 0.68, fill=MID_BLUE)
    txb(s, label, 0.5, y+0.1, 2.6, 0.5, size=13, bold=True, color=WHITE)
    txb(s, text, 3.4, y+0.1, 9.6, 0.55, size=13, color=RGBColor(0xDD,0xEE,0xFF))

txb(s, 'Q & A', 0.5, 6.85, 12.3, 0.55,
    size=18, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

add_notes(s, """SPEAKER NOTES — Slide 10: Conclusion & Q&A

Let me bring it all together.

Salt Typhoon is not a typical breach. The target was national communications infrastructure — the routers that carry everyone's calls and texts — and ultimately the lawful-intercept systems that law enforcement uses to conduct court-ordered surveillance. The strategic impact is irreversible and national-security grade.

The technical path was straightforward: a two-CVE chain against an internet-exposed management interface, yielding unauthenticated root in two steps. The initial flaw scored a perfect 10.0, and over 80 public exploits exist for it.

The persistence mechanism — GRE tunnels, implants, log tampering — produced dwell times of months to years, and CISA has stated they cannot confirm eviction from all affected networks.

The root cause is systemic: management planes should never face the internet, patch windows for network hardware need to shrink dramatically, and the detection gap for network-edge devices needs to be addressed with proper NDR coverage.

Our CVSS v4.0 analysis yields 9.3 Critical for the base scope, with a clear path back to 10.0 if downstream LI impact is credited — which we think is the right framing for a carrier-class attack.

For the final report, we'll expand on the exploit weaponization data, the patch-gap timeline, and map the full detection gap to ATT&CK coverage.

Thank you — we're happy to take questions. [Pause for questions.]

Possible Q&A prep:
Q: Why wasn't the Web UI blocked from the internet? A: Likely a combination of misconfiguration, convenience for remote management, and lack of network segmentation enforcement — compounded by carrier networks that span enormous geographic footprints.
Q: Is the lawful-intercept system still compromised? A: CISA stated they could not confirm full eviction as of the advisory date. Some carriers have indicated remediation, but the full scope is not public.
Q: What's the difference between the CVSS v3.1 10.0 and the v4.0 9.3? A: v3.1 used Scope=Changed to capture downstream impact. v4.0 separates Vulnerable-System from Subsequent-System impact; our base score scopes to the device. Credit downstream LI compromise and you get back to ~10.0.""")

# ════════════════════════════════════════════════════════════════════════════
# SAVE
# ════════════════════════════════════════════════════════════════════════════
prs.save(OUT)
print(f'Saved: {OUT}')
