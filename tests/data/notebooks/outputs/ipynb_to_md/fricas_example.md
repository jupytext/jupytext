---
jupyter:
  kernelspec:
    display_name: FriCAS
    language: spad
    name: jfricas
---

# FriCAS in Jupyter

A few cells run with the [jFriCAS](https://github.com/fricas/jfricas) kernel.


## Polynomials

```spad
-- expand a power and factor it back
p := (x + 1)^3
factor(p - 1)
```

## A function

Functions are defined with `==` and compiled on first use.

```spad
fib(n | n < 2) == n
fib(n) == fib(n - 1) + fib(n - 2)
[fib(i) for i in 0..10]
```

## Calculus

```spad
integrate(1 / (x^2 + 1), x)
```

```spad
D(sin(x) * exp(x), x)
```

System commands start with `)`.

```spad
)set output algebra on
```
