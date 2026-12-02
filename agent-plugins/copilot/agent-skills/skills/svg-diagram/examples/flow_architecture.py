"""Example: architecture / fan-out diagram (the VNet test pipeline).
Run: python3 flow_architecture.py  ->  flow_architecture.svg"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
from svgkit import Diagram, C

d = Diagram("vnt-arch", 780, 430, title="Virtual Network Test Pipeline: two levels of fan-out",
            caption="(1) Subscriptions are known when the run starts, so a template expression creates the stages. "
                    "(2) VNets are known only after discovery, so the matrix reads them at run time.")
d.box(250, 34, 300, 44, "Run parameter SubsIds", ["a list of subscriptions"])
# Label sits between the two connectors, so neither arrow crosses it (found in visual review)
d.lines(312, 96, ["① ${{ each }} at compile time:", "one pair of stages per subscription"], C.blue, 11, step=14)
d.arrow([(300, 78), (300, 118)])                       # straight down into Stage 1
d.arrow([(550, 56), (650, 56), (650, 118)])            # elbow from the box side to the ghost stage
d.box(200, 120, 230, 52, "Stage 1: Discovery", ["AzGraph_<sub> · job query"], C.blue, C.blue_bg)
d.box(14, 112, 170, 70, "Where VNets come from", ["ServiceNow API (RITM)", "PoC: Resource Graph (KQL)"], C.amber, C.amber_bg)
d.arrow([(184, 147), (198, 147)], C.amber, dash=True)
d.arrow([(315, 172), (315, 218)])
d.lines(322, 192, ["output variable", "virtualNetworks (JSON)"], step=14)
d.box(200, 220, 230, 52, "Stage 2: Connectivity Test", ["② matrix at run time: $[ … ]"], C.green, C.green_bg)
for x, n in ((165, "VNet 1"), (267, "VNet 2"), (369, "VNet N")):
    d.box(x, 300, 96, 40, f"job {n}", [], C.green)
d.arrow([(260, 272), (213, 298)]).arrow([(315, 272), (315, 298)]).arrow([(370, 272), (417, 298)])
d.box(140, 358, 350, 52, "each job: Test-vnt.ps1", ["subnet + VM → Run Command tests → cleanup → log to Blob"], C.purple, C.purple_bg)
d.arrow([(315, 340), (315, 356)])
d.box(540, 120, 220, 52, "Stage 1: Discovery", ["second subscription"], C.grey, dash=True)
d.arrow([(650, 172), (650, 218)], C.grey, dash=True)
d.box(540, 220, 220, 52, "Stage 2: Connectivity Test", ["one job per VNet of sub B"], C.grey, dash=True)
d.lines(650, 300, ["stages per subscription run in parallel", "(dependsOn: [] on each discovery stage)"], C.muted, anchor="middle", step=16)
out = d.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "flow_architecture.svg"))
print(out)
