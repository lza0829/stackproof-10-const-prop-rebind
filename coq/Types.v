From Coq Require Import Arith Bool List Lia.
Import ListNotations.

Definition bitwidth : nat := 32.

Inductive fault : Set :=
| FUnderflow
| FDivZero
| FOob
| FMerged.

Inductive outcome (A : Type) : Type :=
| Ok : A -> outcome A
| Err : fault -> outcome A.

Arguments Ok {A}.
Arguments Err {A}.

Definition bind_out {A B} (m : outcome A) (f : A -> outcome B) : outcome B :=
  match m with
  | Ok a => f a
  | Err e => Err e
  end.

Definition map_out {A B} (f : A -> B) (m : outcome A) : outcome B :=
  match m with
  | Ok a => Ok (f a)
  | Err e => Err e
  end.

(** Scaffold default: saturate. Feature tips must unify trap vs saturate across eval/compile/proof. *)
Definition unsigned_sub_policy_saturate : bool := true.

Definition usub (a b : nat) : outcome nat :=
  if Nat.ltb a b then
    if unsigned_sub_policy_saturate then Ok 0 else Err FUnderflow
  else Ok (a - b).

Definition udiv (a b : nat) : outcome nat :=
  if Nat.eqb b 0 then Err FDivZero else Ok (Nat.div a b).

Definition umod (a b : nat) : outcome nat :=
  if Nat.eqb b 0 then Err FDivZero else Ok (Nat.modulo a b).

Definition ushl (a c : nat) : nat :=
  if Nat.leb bitwidth c then 0 else Nat.shiftl a c.

Definition ulshr (a c : nat) : nat :=
  if Nat.leb bitwidth c then 0 else Nat.shiftr a c.
