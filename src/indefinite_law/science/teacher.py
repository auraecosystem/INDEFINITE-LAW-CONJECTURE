"""Transparent local teacher rules; explicitly not an LLM or scientific oracle."""
class AITeacher:
    def teach(self,domain,question,result=None):
        lessons={"math":"Check domain, units, assumptions, and exact versus floating-point output.","physics":"State the physical model, SI units, initial conditions, and neglected forces.","chemistry":"Balancing conserves atoms; it does not prove kinetic feasibility or safety.","quantum":"Amplitudes are complex probability amplitudes; measurement probabilities are squared magnitudes."}
        nexts={"math":"Vary one parameter and compare against an independent derivation.","physics":"Check limiting cases and dimensional consistency, then compare measured data.","chemistry":"Verify phases, charges, thermochemical provenance and hazards. Never mix unknown substances.","quantum":"Compare statevector probabilities with repeated simulated shots and verify gate conventions."}
        if domain not in lessons: raise ValueError("unsupported teaching domain")
        return {"role":"local_rule_based_teacher","explanation":lessons[domain],"result_interpretation":"Model output only; independent validation is required.","next_step":nexts[domain],"limitations":"Educational guidance, not peer review, experimental evidence, or a qualified supervisor."}
