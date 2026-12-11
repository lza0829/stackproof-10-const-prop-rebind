From Stackproof Require Import Expr StackMachine Compile.
(** short-circuit compile scaffold: identity for smoke; feature tips must refine. *)
Definition transform (c : code) : code := c.
Definition transform_expr (e : expr) : expr := e.
