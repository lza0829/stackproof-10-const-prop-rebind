From Coq Require Import List Arith.
From Stackproof Require Import Expr StackMachine Env.
Import ListNotations.

(** Naive compiler: left-then-right for binary ops. Feature tips refine policies. *)
Fixpoint compile (fr : frame) (ex : expr) : code :=
  match ex with
  | ENum n => [IPush n]
  | EVar x =>
      match slot_of fr x with
      | Some i => [ILoadVar i]
      | None => [IPush 0; IHalt] (* intentional weak path for feature work *)
      end
  | EBin BAdd a b => compile fr a ++ compile fr b ++ [IAdd]
  | EBin BSub a b => compile fr a ++ compile fr b ++ [ISub]
  | EBin BMul a b => compile fr a ++ compile fr b ++ [IMul]
  | EBin BDiv a b => compile fr a ++ compile fr b ++ [IDiv]
  | EBin BMod a b => compile fr a ++ compile fr b ++ [IMod]
  | EBin BShl a b => compile fr a ++ compile fr b ++ [IShl]
  | EBin BShr a b => compile fr a ++ compile fr b ++ [IShr]
  | EBin BAnd a b => compile fr a ++ compile fr b ++ [IAnd]
  | EBin BOr a b => compile fr a ++ compile fr b ++ [IOr]
  | EBin BLt a b => compile fr a ++ compile fr b ++ [ILt]
  | EBin BLe a b => compile fr a ++ compile fr b ++ [ILe]
  | EBin BEq a b => compile fr a ++ compile fr b ++ [IEq]
  | EBin BNeq a b => compile fr a ++ compile fr b ++ [INeq]
  | ENot a => compile fr a ++ [INot]
  | EIf c t f =>
      let ct := compile fr t in
      let cf := compile fr f in
      compile fr c ++ [IJumpIfFalse (List.length ct + 1)] ++ ct ++
      [IJump (List.length cf)] ++ cf
  | ELet x rhs body =>
      compile fr rhs ++ compile (push_name fr x) body ++ [IPop]
  | ERepeat _ body acc => compile fr acc ++ compile fr body
  | ELoad idx => compile fr idx ++ [ILoadCell]
  | EStore idx val => compile fr idx ++ compile fr val ++ [IStoreCell]
  end.

Definition compile_top (ex : expr) : code := compile [] ex ++ [IHalt].
