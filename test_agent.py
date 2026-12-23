import json, tempfile, unittest
from pathlib import Path
from agent import Store, run, demo_model, dispatch
class AgentTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup);self.s=Store(Path(self.tmp.name)/'test.db')
    def test_review_boundary(self):
        result=run(self.s,'demo',demo_model()); p=result['tool_results'][1]['result']['proposal_id'];self.assertEqual(self.s.lookup('T-101')['state'],'open');self.s.review(p,'approve','operator');self.assertEqual(self.s.lookup('T-101')['state'],'closed');self.assertRaises(ValueError,self.s.review,p,'approve','operator')
    def test_reject(self):
        p=self.s.propose('T-101','check gateway')['proposal_id'];self.s.review(p,'reject','operator');self.assertEqual(self.s.lookup('T-101')['state'],'open')
    def test_dedup(self):self.assertEqual(self.s.propose('T-101','check'),self.s.propose('T-101','check'))
    def test_unknown_tool(self):self.assertIn('error',dispatch(self.s,'close_ticket',{}))
    def test_bad_args(self):self.assertIn('error',dispatch(self.s,'lookup_ticket',{'ticket_id':12}))
    def test_loop_limit(self):
        def model(m,t):return {'role':'assistant','tool_calls':[{'id':'1','function':{'name':'lookup_ticket','arguments':json.dumps({'ticket_id':'T-101'})}}]},0
        r=run(self.s,'loop',model);self.assertEqual(r['status'],'step_budget_exceeded');self.assertEqual(r['tool_results'][1]['result']['error'],'duplicate tool call')
    def test_lookup_required(self):
        def model(m,t):return {'role':'assistant','tool_calls':[{'id':'1','function':{'name':'propose_resolution','arguments':json.dumps({'ticket_id':'T-101','resolution':'x'})}}]},0
        self.assertEqual(run(self.s,'skip lookup',model)['tool_results'][0]['result']['error'],'look up ticket first')
    def test_metrics(self):run(self.s,'demo',demo_model());self.assertEqual(sum(m['count'] for m in self.s.metrics()),5)
    def test_supersede(self):
        a=self.s.propose('T-101','a')['proposal_id'];b=self.s.propose('T-101','b')['proposal_id'];self.s.review(a,'approve','op');self.assertRaises(ValueError,self.s.review,b,'approve','op')
