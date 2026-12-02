"""Example: sequence diagram (self-hosted agent <-> Azure DevOps).
Run: python3 sequence_agent.py  ->  sequence_agent.svg"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
from svgkit import sequence, C

A, D = "agent", "ado"
d = sequence("ado-agent", "A self-hosted agent always opens the connection: pull model",
    [(A, 170, "Self-hosted agent", "VM in the private network", C.blue, 190),
     (D, 610, "Azure DevOps", "dev.azure.com (Azure Pipelines)", C.purple, 210)],
    [("raw", '<rect x="372" y="80" width="36" height="386" fill="#fee2e2" opacity=".55"/>'),
     ("msg", 104, A, D, "① register (config.cmd, PAT used only now) + agent public key", C.blue, False),
     ("msg", 138, D, A, "listener OAuth token", C.purple, True),
     ("msg", 184, A, D, '② HTTP long poll: "any job for this pool?" (held open)', C.blue, False),
     ("note", 198, D, 190, ["a pipeline run is queued", "for this agent pool"], C.purple),
     ("msg", 276, D, A, "③ job message, encrypted with the agent's public key\n+ job-specific OAuth token", C.purple, True),
     ("note", 290, A, 210, ["④ decrypt with the private key,", "run the steps"], C.blue),
     ("msg", 364, A, D, "⑤ checkout, logs, status, artifacts (with the job token)", C.blue, False),
     ("msg", 410, A, D, "⑥ job done: discard the job token, back to ②", C.blue, False),
     ("raw", '<text x="390" y="484" text-anchor="middle" font-size="10.5" fill="#b91c1c">firewall: outbound HTTPS 443 only</text>')],
    height=498, caption="Azure DevOps never connects to the agent: jobs arrive as the answer to its open long poll.")
out = d.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sequence_agent.svg"))
print(out)
