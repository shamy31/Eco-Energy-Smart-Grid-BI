"""
Fallback LP solver using scipy.optimize.linprog (HiGHS) with PuLP-compatible API.
Used automatically only if the pulp package is not installed:
  - LpProblem, LpMinimize, LpMaximize
  - LpVariable, LpVariable.dicts
  - lpSum, LpStatus, LpStatusOptimal, value, PULP_CBC_CMD
"""
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import lil_matrix

LpMinimize = 1
LpMaximize = -1
LpStatusOptimal = 1
LpStatus = {
    1: "Optimal",
    0: "Not Solved",
    -1: "Infeasible",
    -2: "Unbounded",
    -3: "Undefined"
}

class LpAffineExpression:
    def __init__(self, terms=None, constant=0.0):
        self.terms = dict(terms) if terms else {}
        self.constant = float(constant)

    def _coerce(self, other):
        if isinstance(other, LpAffineExpression):
            return other
        if isinstance(other, LpVariable):
            return LpAffineExpression({other: 1.0}, 0.0)
        if isinstance(other, (int, float, np.number)):
            return LpAffineExpression({}, float(other))
        raise TypeError(f"Unsupported operand type: {type(other)}")

    def __add__(self, other):
        o = self._coerce(other)
        new_terms = dict(self.terms)
        for v, c in o.terms.items():
            new_terms[v] = new_terms.get(v, 0.0) + c
        return LpAffineExpression(new_terms, self.constant + o.constant)

    def __radd__(self, other):
        return self.__add__(other)

    def __sub__(self, other):
        o = self._coerce(other)
        new_terms = dict(self.terms)
        for v, c in o.terms.items():
            new_terms[v] = new_terms.get(v, 0.0) - c
        return LpAffineExpression(new_terms, self.constant - o.constant)

    def __rsub__(self, other):
        o = self._coerce(other)
        return o.__sub__(self)

    def __mul__(self, other):
        if isinstance(other, (int, float, np.number)):
            f = float(other)
            return LpAffineExpression({v: c * f for v, c in self.terms.items()}, self.constant * f)
        raise TypeError("Can only multiply LpAffineExpression by scalar")

    def __rmul__(self, other):
        return self.__mul__(other)

    def __truediv__(self, other):
        if isinstance(other, (int, float, np.number)):
            return self.__mul__(1.0 / float(other))
        raise TypeError("Can only divide LpAffineExpression by scalar")

    def __neg__(self):
        return self.__mul__(-1.0)

    def __le__(self, other):
        diff = self - other
        return LpConstraint(diff.terms, "<=", -diff.constant)

    def __ge__(self, other):
        diff = self - other
        return LpConstraint(diff.terms, ">=", -diff.constant)

    def __eq__(self, other):
        diff = self - other
        return LpConstraint(diff.terms, "==", -diff.constant)

    def value(self):
        return sum(v.varValue * c for v, c in self.terms.items()) + self.constant


class LpVariable(LpAffineExpression):
    _counter = 0

    def __init__(self, name, lowBound=None, upBound=None, cat="Continuous"):
        self.name = name
        self.lowBound = lowBound
        self.upBound = upBound
        self.cat = cat
        self.varValue = 0.0
        self._id = LpVariable._counter
        LpVariable._counter += 1
        super().__init__({self: 1.0}, 0.0)

    def __hash__(self):
        return self._id

    def __repr__(self):
        return f"LpVariable({self.name})"

    def value(self):
        return self.varValue

    @classmethod
    def dicts(cls, name, indices, lowBound=None, upBound=None, cat="Continuous"):
        return {idx: cls(f"{name}_{idx}", lowBound=lowBound, upBound=upBound, cat=cat) for idx in indices}


class LpConstraint:
    def __init__(self, terms, sense, rhs, name=""):
        self.terms = terms
        self.sense = sense
        self.rhs = float(rhs)
        self.name = name


class LpProblem:
    def __init__(self, name="NoName", sense=LpMinimize):
        self.name = name
        self.sense = sense
        self.objective = None
        self.constraints = []
        self.status = 0

    def __iadd__(self, other):
        if isinstance(other, tuple):
            item, name = other
        else:
            item, name = other, ""

        if isinstance(item, LpConstraint):
            item.name = name
            self.constraints.append(item)
        elif isinstance(item, LpAffineExpression):
            self.objective = item
        elif isinstance(item, (int, float, np.number)):
            self.objective = LpAffineExpression({}, float(item))
        else:
            raise TypeError(f"Cannot add {type(item)} to LpProblem")
        return self

    def solve(self, solver=None):
        var_set = {}
        if self.objective:
            for v in self.objective.terms:
                var_set[v._id] = v
        for con in self.constraints:
            for v in con.terms:
                var_set[v._id] = v

        vars_list = [var_set[k] for k in sorted(var_set.keys())]
        id_to_col = {v._id: i for i, v in enumerate(vars_list)}
        n_vars = len(vars_list)

        c = np.zeros(n_vars)
        if self.objective:
            for v, coeff in self.objective.terms.items():
                c[id_to_col[v._id]] = coeff * (1.0 if self.sense == LpMinimize else -1.0)

        bounds = [(v.lowBound, v.upBound) for v in vars_list]

        ub_cons = [con for con in self.constraints if con.sense in ("<=", ">=")]
        eq_cons = [con for con in self.constraints if con.sense == "=="]

        if ub_cons:
            A_ub = lil_matrix((len(ub_cons), n_vars), dtype=float)
            b_ub = np.zeros(len(ub_cons), dtype=float)
            for r_idx, con in enumerate(ub_cons):
                mult = 1.0 if con.sense == "<=" else -1.0
                for v, coeff in con.terms.items():
                    if coeff != 0.0:
                        A_ub[r_idx, id_to_col[v._id]] = mult * coeff
                b_ub[r_idx] = mult * con.rhs
            A_ub = A_ub.tocsc()
        else:
            A_ub, b_ub = None, None

        if eq_cons:
            A_eq = lil_matrix((len(eq_cons), n_vars), dtype=float)
            b_eq = np.zeros(len(eq_cons), dtype=float)
            for r_idx, con in enumerate(eq_cons):
                for v, coeff in con.terms.items():
                    if coeff != 0.0:
                        A_eq[r_idx, id_to_col[v._id]] = coeff
                b_eq[r_idx] = con.rhs
            A_eq = A_eq.tocsc()
        else:
            A_eq, b_eq = None, None

        res = linprog(c, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq, bounds=bounds, method="highs")
        if res.success:
            self.status = 1
            for i, v in enumerate(vars_list):
                v.varValue = float(res.x[i])
        else:
            self.status = -1
        return self.status


def lpSum(vector):
    res_terms = {}
    res_const = 0.0
    for item in vector:
        if isinstance(item, LpVariable):
            res_terms[item] = res_terms.get(item, 0.0) + 1.0
        elif isinstance(item, LpAffineExpression):
            for v, c in item.terms.items():
                res_terms[v] = res_terms.get(v, 0.0) + c
            res_const += item.constant
        elif isinstance(item, (int, float, np.number)):
            res_const += float(item)
    return LpAffineExpression(res_terms, res_const)


def value(obj):
    if hasattr(obj, "value"):
        return obj.value()
    if isinstance(obj, (int, float, np.number)):
        return float(obj)
    return None


class PULP_CBC_CMD:
    def __init__(self, msg=False, *args, **kwargs):
        self.msg = msg
