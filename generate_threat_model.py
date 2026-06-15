"""
Salt Typhoon STRIDE Threat Model — Figure 1
Data Flow Diagram (DFD) with STRIDE annotations
"""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, Rectangle
import matplotlib.patheffects as pe

# ── canvas ──────────────────────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(24, 16))
ax.set_xlim(0, 24)
ax.set_ylim(0, 16)
ax.axis('off')
fig.patch.set_facecolor('#FAFAFA')

# ── colour palette ───────────────────────────────────────────────────────────
C_EXT   = '#EBEBEB'   # external entity fill
C_PROC  = '#D6EAFF'   # process fill
C_STORE = '#FFFAE0'   # data-store fill
C_CROWN = '#FFE082'   # crown-jewel store fill
C_SYSLOG= '#FFE0E0'   # syslog store fill (tamper target)

TB_INTERNET = '#CC2200'
TB_MGMT     = '#1155CC'
TB_FWD      = '#1E7A1E'
TB_LI       = '#994400'

FLOW_ATK  = '#CC2200'   # malicious flow
FLOW_NORM = '#1155CC'   # benign flow
FLOW_INTL = '#884400'   # internal pivot / abuse


# ────────────────────────────────────────────────────────────────────────────
# HELPERS
# ────────────────────────────────────────────────────────────────────────────

def ext_entity(ax, cx, cy, w, h, line1, line2=''):
    """External entity: rectangle with double border."""
    gap = 0.13
    # outer rectangle
    ax.add_patch(FancyBboxPatch((cx - w/2 - gap, cy - h/2 - gap),
                                w + 2*gap, h + 2*gap,
                                boxstyle='square,pad=0',
                                facecolor='white', edgecolor='#111111', linewidth=2.2))
    # inner rectangle (filled)
    ax.add_patch(FancyBboxPatch((cx - w/2, cy - h/2),
                                w, h,
                                boxstyle='square,pad=0',
                                facecolor=C_EXT, edgecolor='#111111', linewidth=1.4))
    ax.text(cx, cy + (0.18 if line2 else 0), line1,
            ha='center', va='center', fontsize=8.5, fontweight='bold')
    if line2:
        ax.text(cx, cy - 0.25, line2,
                ha='center', va='center', fontsize=7.5, color='#444444', style='italic')


def process_box(ax, cx, cy, w, h, line1, line2='', fill=C_PROC):
    """Process: rounded rectangle."""
    ax.add_patch(FancyBboxPatch((cx - w/2, cy - h/2),
                                w, h,
                                boxstyle='round,pad=0.12',
                                facecolor=fill, edgecolor='#1155CC', linewidth=2.2,
                                zorder=3))
    ax.text(cx, cy + (0.22 if line2 else 0), line1,
            ha='center', va='center', fontsize=9, fontweight='bold',
            color='#0A0A3A', zorder=4)
    if line2:
        ax.text(cx, cy - 0.28, line2,
                ha='center', va='center', fontsize=7.5, color='#2244AA',
                zorder=4)


def data_store(ax, cx, cy, w, h, line1, line2='', fill=C_STORE):
    """Data store: open-ended rectangle (double top/bottom bars)."""
    x0, y0 = cx - w/2, cy - h/2
    ax.add_patch(Rectangle((x0, y0), w, h,
                            facecolor=fill, edgecolor='#AA8800', linewidth=1.8,
                            zorder=3))
    for dy in [0, h]:
        ax.plot([x0, x0+w], [y0+dy, y0+dy], color='#AA8800', lw=1.8, zorder=4)
    for dy, off in [(h, -0.14), (0, 0.14)]:
        ax.plot([x0, x0+w], [y0+dy+(-off), y0+dy+(-off)],
                color='#AA8800', lw=0.9, zorder=4)
    ax.text(cx, cy + (0.18 if line2 else 0), line1,
            ha='center', va='center', fontsize=8, fontweight='bold',
            color='#4A3000', zorder=5)
    if line2:
        ax.text(cx, cy - 0.22, line2,
                ha='center', va='center', fontsize=7.2, color='#6A4A00', zorder=5)


def trust_boundary(ax, x0, y0, w, h, label, color, label_above=True):
    """Trust boundary: dashed rounded rectangle."""
    ax.add_patch(FancyBboxPatch((x0, y0), w, h,
                                boxstyle='round,pad=0.18',
                                facecolor='none', edgecolor=color,
                                linewidth=2.2, linestyle=(0, (6, 3)),
                                zorder=1))
    lx = x0 + w/2
    ly = y0 + h + 0.18 if label_above else y0 - 0.22
    va = 'bottom' if label_above else 'top'
    ax.text(lx, ly, label, ha='center', va=va,
            fontsize=8, color=color, fontweight='bold', style='italic', zorder=2)


def arrow(ax, x1, y1, x2, y2, label='', color=FLOW_ATK, lw=1.7,
          shrink=15, conn='arc3,rad=0.0'):
    ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle='-|>', color=color, lw=lw,
                                connectionstyle=conn,
                                shrinkA=shrink, shrinkB=shrink),
                zorder=5)
    if label:
        mx, my = (x1+x2)/2, (y1+y2)/2
        ax.text(mx, my, label, ha='center', va='center', fontsize=6.8,
                color=color,
                bbox=dict(facecolor='white', alpha=0.85, edgecolor='none', pad=1.5),
                zorder=6)


def stride_badge(ax, cx, cy, codes, color='#880000'):
    """Small STRIDE badge (e.g. 'S, T, E')."""
    ax.text(cx, cy, codes, ha='center', va='center', fontsize=7.2,
            color=color, fontweight='bold', zorder=7,
            bbox=dict(facecolor='#FFE8E8', edgecolor=color,
                      boxstyle='round,pad=0.3', linewidth=1.2))


# ════════════════════════════════════════════════════════════════════════════
# TRUST BOUNDARIES  (drawn first so they sit behind elements)
# ════════════════════════════════════════════════════════════════════════════

# 1 – Internet / untrusted zone  (wraps both attacker actors)
trust_boundary(ax,  0.25, 11.4, 9.0, 4.0, 'INTERNET / UNTRUSTED ZONE', TB_INTERNET)

# 2 – Telecom management plane  (wraps Web UI)
trust_boundary(ax,  8.2,  9.5, 7.4, 3.1, 'MANAGEMENT PLANE', TB_MGMT)

# 3 – Carrier forwarding / data plane  (large central zone)
trust_boundary(ax,  7.8,  1.3, 11.8, 8.5, 'CARRIER FORWARDING / DATA PLANE', TB_FWD)

# 4 – Lawful-intercept enclave  (inner zone, top-right of forwarding plane)
trust_boundary(ax, 15.2,  2.2,  5.4, 5.6, 'LAWFUL-INTERCEPT ENCLAVE', TB_LI)


# ════════════════════════════════════════════════════════════════════════════
# EXTERNAL ENTITIES
# ════════════════════════════════════════════════════════════════════════════

ext_entity(ax,  2.2, 14.0, 3.6, 1.1, 'Salt Typhoon Operator', '(External Threat Actor / PRC)')
ext_entity(ax,  7.2, 14.0, 3.4, 1.1, 'Legitimate Network Admin', '(Intended Mgmt User)')
ext_entity(ax, 20.5,  8.5, 3.0, 1.1, 'Attacker C2 /','GRE Tunnel Egress')


# ════════════════════════════════════════════════════════════════════════════
# PROCESSES
# ════════════════════════════════════════════════════════════════════════════

process_box(ax, 12.0, 11.2, 6.8, 1.5,
            'IOS XE Web UI  (HTTP/HTTPS)',
            'Primary Entry Point — CVE-2023-20198 / CVE-2023-20273',
            fill='#B8D4FF')

process_box(ax, 11.5,  8.0, 6.2, 1.5,
            'Router OS / Forwarding Plane',
            'Device Control Plane  •  Root Access Gained',
            fill='#C8E6C9')

process_box(ax, 14.5,  5.8, 4.4, 1.3,
            'AAA Service',
            '(TACACS+ / RADIUS)',
            fill='#E1BEE7')

process_box(ax, 17.2,  4.5, 4.0, 1.2,
            'LI Mediation',
            '(Lawful-Intercept System)',
            fill='#FFCC80')


# ════════════════════════════════════════════════════════════════════════════
# DATA STORES
# ════════════════════════════════════════════════════════════════════════════

data_store(ax,  9.5, 6.0, 3.6, 1.0,
           'Running-Config &', 'Credential Store')

data_store(ax,  9.5, 4.4, 3.6, 1.0,
           'Subscriber Traffic &', 'CDRs / Metadata')

data_store(ax, 13.0, 4.4, 3.4, 1.0,
           'Device / Syslog Logs', '(Tampered for Repudiation)',
           fill=C_SYSLOG)

data_store(ax, 17.5, 2.9, 3.8, 1.0,
           '★  LI Target List', '(Crown-Jewel Asset)',
           fill=C_CROWN)


# ════════════════════════════════════════════════════════════════════════════
# DATA FLOW ARROWS
# ════════════════════════════════════════════════════════════════════════════

# Salt Typhoon → Web UI  (malicious HTTP exploit)
arrow(ax,  3.5, 13.5, 10.5, 12.0,
      'CVE-2023-20198 exploit\n(crafted HTTP/S request)',
      color=FLOW_ATK, conn='arc3,rad=-0.12')

# Legit Admin → Web UI  (normal mgmt)
arrow(ax,  7.2, 13.4, 11.0, 12.0,
      'Legitimate HTTPS mgmt\n(baseline / spoofed)',
      color=FLOW_NORM, conn='arc3,rad=0.0')

# Web UI → Router OS  (CVE-2023-20273: command injection → root/implant)
arrow(ax, 12.0, 10.45, 12.0, 8.75,
      'CVE-2023-20273\ncmd-inject → root + implant',
      color=FLOW_ATK, conn='arc3,rad=0.0')

# Router OS ↔ AAA  (credential abuse / auth redirect)
arrow(ax, 14.0, 8.0, 14.5, 6.45,
      'Auth abuse / redirect\n(MITRE T1556)',
      color=FLOW_INTL, conn='arc3,rad=0.0')
arrow(ax, 14.7, 6.45, 14.2, 8.0,
      '', color=FLOW_INTL, conn='arc3,rad=0.0')

# Router OS → Running-config  (write implant / modify config / ACL)
arrow(ax,  9.9, 8.0,  9.5, 6.5,
      'Config mod / ACL\nwhitelist (T1601)',
      color=FLOW_ATK, conn='arc3,rad=0.12')

# Router OS → Subscriber CDRs  (intercept / exfil)
arrow(ax,  9.5, 7.7,  9.5, 4.9,
      'Intercept subscriber\ntraffic / CDRs',
      color=FLOW_ATK, conn='arc3,rad=0.25')

# Router OS → Syslog  (tamper / clear)
arrow(ax, 12.5, 7.25, 13.0, 4.9,
      'Clear / tamper\nlogs (Repudiation)',
      color=FLOW_INTL, conn='arc3,rad=-0.1')

# Router OS → LI Mediation  (lateral pivot into enclave)
arrow(ax, 14.0, 7.3, 16.2, 5.1,
      'Lateral pivot\nto LI enclave',
      color=FLOW_ATK, conn='arc3,rad=-0.2')

# LI Mediation → LI Target List  (access / exfil crown jewel)
arrow(ax, 17.5, 3.9, 17.5, 3.4,
      'Access crown-jewel\ntarget list',
      color=FLOW_ATK, conn='arc3,rad=0.0')

# Router OS → C2 / GRE Egress  (exfiltration tunnel)
arrow(ax, 14.6, 8.2, 20.0, 8.7,
      'GRE/IPsec tunnel\nexfiltration (T1048)',
      color=FLOW_ATK, conn='arc3,rad=-0.15')


# ════════════════════════════════════════════════════════════════════════════
# STRIDE BADGES
# ════════════════════════════════════════════════════════════════════════════

stride_badge(ax, 15.2, 12.2, 'S · E')          # Web UI  (Spoofing, EoP)
stride_badge(ax, 13.8,  8.9, 'S · T · R · I · D · E')  # Router OS (all six)
stride_badge(ax, 16.6,  6.25, 'S · T')         # AAA  (Spoofing, Tampering)
stride_badge(ax, 18.5,  4.85, 'I · R')         # LI Mediation (Info Disc, Repud.)
stride_badge(ax,  9.5,  6.9, 'T · I')          # Running-config (Tamper, InfoDisc)
stride_badge(ax, 13.2,  3.8, 'R', color='#884400')  # Syslog (Repudiation)
stride_badge(ax, 17.4,  3.7, 'I', color='#884400')  # LI Target List (Info Disc)


# ════════════════════════════════════════════════════════════════════════════
# LEGEND
# ════════════════════════════════════════════════════════════════════════════

lx, ly = 0.3, 1.0
legend_items = [
    ('External Entity',    '#EBEBEB', '#111111', 'square,pad=0'),
    ('Process',            '#D6EAFF', '#1155CC', 'round,pad=0.1'),
]

ax.text(lx, ly + 8.5, 'LEGEND', fontsize=9, fontweight='bold', color='#222222')

# External entity
ax.add_patch(FancyBboxPatch((lx-0.1, ly+7.85), 2.0+0.2, 0.55+0.1,
                             boxstyle='square,pad=0', facecolor='white',
                             edgecolor='#111111', linewidth=2.2))
ax.add_patch(FancyBboxPatch((lx, ly+7.9), 2.0, 0.5,
                             boxstyle='square,pad=0', facecolor=C_EXT,
                             edgecolor='#111111', linewidth=1.4))
ax.text(lx+2.3, ly+8.15, '= External Entity (Actor)', fontsize=8, va='center')

# Process
ax.add_patch(FancyBboxPatch((lx, ly+7.1), 2.0, 0.5,
                             boxstyle='round,pad=0.08', facecolor=C_PROC,
                             edgecolor='#1155CC', linewidth=2.2))
ax.text(lx+2.3, ly+7.35, '= Process', fontsize=8, va='center')

# Data store
ax.add_patch(Rectangle((lx, ly+6.3), 2.0, 0.5,
                        facecolor=C_STORE, edgecolor='#AA8800', linewidth=1.8))
for dy in [0, 0.5]:
    ax.plot([lx, lx+2.0], [ly+6.3+dy, ly+6.3+dy], color='#AA8800', lw=1.8)
ax.text(lx+2.3, ly+6.55, '= Data Store', fontsize=8, va='center')

# Trust boundary
ax.add_patch(FancyBboxPatch((lx, ly+5.5), 2.0, 0.5,
                             boxstyle='round,pad=0.08', facecolor='none',
                             edgecolor=TB_INTERNET, linewidth=2,
                             linestyle=(0, (6, 3))))
ax.text(lx+2.3, ly+5.75, '= Trust Boundary', fontsize=8, va='center')

# Attack flow
ax.annotate('', xy=(lx+2.0, ly+4.95), xytext=(lx, ly+4.95),
            arrowprops=dict(arrowstyle='-|>', color=FLOW_ATK, lw=1.7))
ax.text(lx+2.3, ly+4.95, '= Malicious / Attack Flow', fontsize=8, va='center',
        color=FLOW_ATK)

# Normal flow
ax.annotate('', xy=(lx+2.0, ly+4.3), xytext=(lx, ly+4.3),
            arrowprops=dict(arrowstyle='-|>', color=FLOW_NORM, lw=1.7))
ax.text(lx+2.3, ly+4.3, '= Legitimate Data Flow', fontsize=8, va='center',
        color=FLOW_NORM)

# Internal pivot
ax.annotate('', xy=(lx+2.0, ly+3.65), xytext=(lx, ly+3.65),
            arrowprops=dict(arrowstyle='-|>', color=FLOW_INTL, lw=1.7))
ax.text(lx+2.3, ly+3.65, '= Internal Pivot / Abuse', fontsize=8, va='center',
        color=FLOW_INTL)

# STRIDE key
ax.text(lx, ly+2.8, 'STRIDE KEY', fontsize=8, fontweight='bold', color='#222222')
stride_codes = [
    ('S', 'Spoofing'),
    ('T', 'Tampering'),
    ('R', 'Repudiation'),
    ('I', 'Information Disclosure'),
    ('D', 'Denial of Service'),
    ('E', 'Elevation of Privilege'),
]
for i, (code, desc) in enumerate(stride_codes):
    ax.text(lx,      ly + 2.3 - i*0.38, f'{code}', fontsize=8.5, fontweight='bold',
            color='#880000')
    ax.text(lx+0.45, ly + 2.3 - i*0.38, f'= {desc}', fontsize=8, color='#333333')


# ════════════════════════════════════════════════════════════════════════════
# TITLE  &  CAPTION
# ════════════════════════════════════════════════════════════════════════════

ax.text(13.5, 15.6,
        'Figure 1 — Salt Typhoon STRIDE Threat Model (Data Flow Diagram)',
        ha='center', va='top', fontsize=15, fontweight='bold', color='#0A0A3A')

ax.text(13.5, 15.1,
        'Campaign: IOS XE Web UI chain exploit (CVE-2023-20198 + CVE-2023-20273) → '
        'Carrier core persistence → Lawful-Intercept enclave compromise',
        ha='center', va='top', fontsize=9.5, color='#444444', style='italic')

# ── separator line ───────────────────────────────────────────────────────────
ax.axhline(y=15.0, xmin=0, xmax=1, color='#AAAAAA', lw=0.8, linestyle='-')

# ── save ─────────────────────────────────────────────────────────────────────
out_path = '/home/user/CyberScripts/salt_typhoon_threat_model_figure1.png'
plt.savefig(out_path, dpi=180, bbox_inches='tight', facecolor='#FAFAFA')
plt.close()
print(f'Saved: {out_path}')
