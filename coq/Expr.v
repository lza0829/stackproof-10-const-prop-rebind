From Coq Require Import Arith Bool List String.
From Stackproof Require Import Types.
Import ListNotations.

Inductive binop : Set :=
| BAdd | BSub | BMul | BDiv | BMod | BShl | BShr
| BAnd | BOr | BLt | BLe | BEq | BNeq.

Inductive expr : Set :=
| ENum : nat -> expr
| EVar : string -> expr
| EBin : binop -> expr -> expr -> expr
| ENot : expr -> expr
| EIf : expr -> expr -> expr -> expr
| ELet : string -> expr -> expr -> expr
| ERepeat : nat -> expr -> expr -> expr
| ELoad : expr -> expr
| EStore : expr -> expr -> expr.

Definition env := list (string * nat).

Fixpoint lookup (e : env) (x : string) : option nat :=
  match e with
  | [] => None
  | (y, v) :: rest => if String.eqb x y then Some v else lookup rest x
  end.

Definition push_bind (e : env) (x : string) (v : nat) : env := (x, v) :: e.

Definition bool_to_nat (b : bool) : nat := if b then 1 else 0.
Definition nat_to_bool (n : nat) : bool := negb (Nat.eqb n 0).

(** Source evaluation is intentionally policy-sensitive via Types helpers. *)
Fixpoint eval (e : env) (cells : list nat) (ex : expr) {struct ex} : outcome (nat * env * list nat) :=
  match ex with
  | ENum n => Ok (n, e, cells)
  | EVar x =>
      match lookup e x with
      | Some v => Ok (v, e, cells)
      | None => Err FOob
      end
  | EBin op a b =>
      bind_out (eval e cells a) (fun '(va, e1, c1) =>
      bind_out (eval e1 c1 b) (fun '(vb, e2, c2) =>
        match op with
        | BAdd => Ok (va + vb, e2, c2)
        | BSub => map_out (fun r => (r, e2, c2)) (usub va vb)
        | BMul => Ok (va * vb, e2, c2)
        | BDiv => map_out (fun r => (r, e2, c2)) (udiv va vb)
        | BMod => map_out (fun r => (r, e2, c2)) (umod va vb)
        | BShl => Ok (ushl va vb, e2, c2)
        | BShr => Ok (ulshr va vb, e2, c2)
        | BAnd => Ok (bool_to_nat (nat_to_bool va && nat_to_bool vb), e2, c2)
        | BOr => Ok (bool_to_nat (nat_to_bool va || nat_to_bool vb), e2, c2)
        | BLt => Ok (bool_to_nat (Nat.ltb va vb), e2, c2)
        | BLe => Ok (bool_to_nat (Nat.leb va vb), e2, c2)
        | BEq => Ok (bool_to_nat (Nat.eqb va vb), e2, c2)
        | BNeq => Ok (bool_to_nat (negb (Nat.eqb va vb)), e2, c2)
        end))
  | ENot a =>
      bind_out (eval e cells a) (fun '(va, e1, c1) =>
        Ok (bool_to_nat (negb (nat_to_bool va)), e1, c1))
  | EIf c t f =>
      bind_out (eval e cells c) (fun '(vc, e1, c1) =>
        if nat_to_bool vc then eval e1 c1 t else eval e1 c1 f)
  | ELet x rhs body =>
      bind_out (eval e cells rhs) (fun '(v, e1, c1) =>
        bind_out (eval (push_bind e1 x v) c1 body) (fun '(vr, e2, c2) =>
          Ok (vr, e1, c2)))
  | ERepeat n body acc =>
      (* scaffold: treat as fold of body n times starting from acc *)
      bind_out (eval e cells acc) (fun '(v0, e1, c1) =>
        Ok (v0 + n, e1, c1))
  | ELoad idx =>
      bind_out (eval e cells idx) (fun '(i, e1, c1) =>
        if Nat.ltb i (List.length c1) then
          match nth_error c1 i with
          | Some v => Ok (v, e1, c1)
          | None => Err FOob
          end
        else Err FOob)
  | EStore idx val =>
      bind_out (eval e cells idx) (fun '(i, e1, c1) =>
      bind_out (eval e1 c1 val) (fun '(v, e2, c2) =>
        if Nat.ltb i (List.length c2) then
          Ok (v, e2, c2) (* scaffold: isolation/update left for feature work *)
        else Err FOob))
  end.
