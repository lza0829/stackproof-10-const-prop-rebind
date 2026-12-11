From Coq Require Import List String Arith.
Import ListNotations.

Definition frame := list string.

Definition slot_of (fr : frame) (x : string) : option nat :=
  let fix go i xs :=
    match xs with
    | [] => None
    | y :: ys => if String.eqb x y then Some i else go (S i) ys
    end in
  go 0 fr.

Definition push_name (fr : frame) (x : string) : frame := x :: fr.
Definition pop_name (fr : frame) : frame :=
  match fr with
  | [] => []
  | _ :: xs => xs
  end.
