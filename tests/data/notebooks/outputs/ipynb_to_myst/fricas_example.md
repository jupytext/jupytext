---
kernelspec:
  display_name: FriCAS
  language: spad
  name: jfricas
---

# FriCAS in Jupyter

A few cells run with the [jFriCAS](https://github.com/fricas/jfricas) kernel.

+++

## Polynomials

```{code-cell}
-- expand a power and factor it back
p := (x + 1)^3
factor(p - 1)
```

## A function

Functions are defined with `==` and compiled on first use.

```{code-cell}
fib(n | n < 2) == n
fib(n) == fib(n - 1) + fib(n - 2)
[fib(i) for i in 0..10]
```

## Calculus

```{code-cell}
integrate(1 / (x^2 + 1), x)
```

```{code-cell}
D(sin(x) * exp(x), x)
```

System commands start with `)`.

```{code-cell}
)set output algebra on
```
