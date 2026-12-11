From Coq Require Import Arith Bool List Lia.
From Stackproof Require Import Types.
Import ListNotations.

Inductive instr : Set :=
| IPush (n : nat)
| ILoadVar (slot : nat)
| IAdd | ISub | IMul | IDiv | IMod
| IShl | IShr
| IAnd | IOr | INot
| ILt | ILe | IEq | INeq
| IJump (off : nat)
| IJumpIfFalse (off : nat)
| IPop
| IDup
| ILoadCell | IStoreCell
| IHalt.

Definition code := list instr.
Definition stack := list nat.

Inductive step_result : Type :=
| StepOk : nat -> stack -> list nat -> step_result
| StepErr : fault -> step_result
| StepDone : nat -> stack -> list nat -> step_result.

Definition pop2 (st : stack) : option (nat * nat * stack) :=
  match st with
  | b :: a :: rest => Some (a, b, rest)
  | _ => None
  end.

Definition pop1 (st : stack) : option (nat * stack) :=
  match st with
  | a :: rest => Some (a, rest)
  | _ => None
  end.

Fixpoint run_n (fuel : nat) (pc : nat) (C : code) (st : stack) (cells : list nat) : step_result :=
  match fuel with
  | 0 => StepErr FMerged
  | S fuel' =>
      match nth_error C pc with
      | None => StepErr FOob
      | Some IHalt =>
          match st with
          | v :: rest => StepDone v rest cells
          | [] => StepErr FOob
          end
      | Some (IPush n) => run_n fuel' (S pc) C (n :: st) cells
      | Some IAdd =>
          match pop2 st with
          | Some (a, b, rest) => run_n fuel' (S pc) C ((a + b) :: rest) cells
          | None => StepErr FOob
          end
      | Some ISub =>
          match pop2 st with
          | Some (a, b, rest) =>
              match usub a b with
              | Ok r => run_n fuel' (S pc) C (r :: rest) cells
              | Err e => StepErr e
              end
          | None => StepErr FOob
          end
      | Some IMul =>
          match pop2 st with
          | Some (a, b, rest) => run_n fuel' (S pc) C ((a * b) :: rest) cells
          | None => StepErr FOob
          end
      | Some IDiv =>
          match pop2 st with
          | Some (a, b, rest) =>
              match udiv a b with
              | Ok r => run_n fuel' (S pc) C (r :: rest) cells
              | Err e => StepErr e
              end
          | None => StepErr FOob
          end
      | Some IJump off => run_n fuel' (pc + S off) C st cells
      | Some (IJumpIfFalse off) =>
          match pop1 st with
          | Some (v, rest) =>
              if Nat.eqb v 0 then run_n fuel' (pc + S off) C rest cells
              else run_n fuel' (S pc) C rest cells
          | None => StepErr FOob
          end
      | Some IPop =>
          match pop1 st with
          | Some (_, rest) => run_n fuel' (S pc) C rest cells
          | None => StepErr FOob
          end
      | Some _ => run_n fuel' (S pc) C st cells (* other ops scaffolded *)
      end
  end.
