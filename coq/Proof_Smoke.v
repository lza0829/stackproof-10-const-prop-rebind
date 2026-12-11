From Coq Require Import Arith List.
From Stackproof Require Import Types Expr StackMachine Compile.
Import ListNotations.

Example smoke_add :
  match eval [] [] (EBin BAdd (ENum 1) (ENum 2)) with
  | Ok (3, _, _) => True
  | _ => False
  end.
Proof. simpl. exact I. Qed.

Example smoke_compile_len :
  Nat.ltb 0 (List.length (compile_top (EBin BAdd (ENum 1) (ENum 2)))) = true.
Proof. reflexivity. Qed.
