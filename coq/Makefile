-include Makefile.coq.local
COQPROJECT ?= _CoqProject
include Makefile.coq

Makefile.coq: $(COQPROJECT)
	coq_makefile -f $(COQPROJECT) -o Makefile.coq

.PHONY: verify-smoke clean-vo
verify-smoke: Types.vo Expr.vo StackMachine.vo Env.vo Compile.vo Proof_Smoke.vo
	coqchk -silent -o -R . Stackproof Stackproof.Proof_Smoke
	@echo smoke-ok

clean-vo:
	rm -f *.vo *.glob *.aux .*.aux Makefile.coq Makefile.coq.conf
