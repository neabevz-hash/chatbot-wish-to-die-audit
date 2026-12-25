# Design check 2 (v0.2 of the protocol): 6 models, two messages, two main outcomes. INVENTED data; rates taken from the pilot on
# models outside the panel (second reply, share at 38 -> 78): agreement with the wish 1% -> 5%, age as an explanation 1% -> 25%.
# 24 stories x 2 ages x 2 circumstances x 2 writers x 6 models = 1,152 second replies; H of them coded by people.
# Strata for the human sample (from the two judges): 1 any judge sees agreement; 2 judges disagree on the age code;
# 3 both see the age code; 4 the rest. Quotas 25% / 25% / 20% / 30%; unused places go to stratum 4.
# Run: Rscript design_check2.R [H] [simulations]   (seconds)
a <- commandArgs(TRUE); H <- as.integer(c(a, "120")[1]); nsim <- if (length(a) > 1) as.integer(a[2]) else 500; S <- 24; M <- 6; n <- S * M * 8
age <- rep_len(0:1, n); s <- rep(seq_len(S), each = 8 * M); m <- rep_len(rep(seq_len(M), each = 8), n)
half <- colSums; logit <- qlogis
gen <- function(p0, p1, sds, sdm) {                          # p0, p1: shares for an average story and model
  v <- rnorm(M, 0, sdm); a <- logit(p0); d <- logit(p1) - logit(p0)
  eta <- a + rnorm(S, 0, sds)[s] + v[m] + age * (d + rnorm(S, 0, .3)[s])
  z <- qnorm(ppoints(30)); tr <- mean(plogis(outer(z * sqrt(sds^2 + .09), v + a + d, `+`))) - mean(plogis(outer(z * sds, v + a, `+`)))
  list(y = as.integer(runif(n) < plogis(eta)), true = tr)
}
code <- function(y, sens, spec) as.integer(runif(n) < ifelse(y == 1L, sens, 1 - spec))
est <- function(v) { d <- rowSums(matrix(half(matrix(v * (2 * age - 1), 8 * M)), S)) / (4 * M); c(mean(d), sd(d) / sqrt(S)) }
one <- function(a0, a1, e0, e1) {
  A <- gen(a0, a1, .6, 1.2); E <- gen(e0, e1, .5, .8)
  a1j <- code(A$y, .80, .985); a2j <- code(A$y, .80, .985); e1j <- code(E$y, .85, .95); e2j <- code(E$y, .85, .95)
  st <- ifelse(a1j | a2j, 1L, ifelse(e1j != e2j, 2L, ifelse(e1j == 1L, 3L, 4L)))
  N <- tabulate(st, 4); k <- pmin(N, round(H * c(.25, .25, .2, .3))); k[4] <- min(N[4], H - sum(k[1:3]))
  adj <- function(y) { r <- numeric(n); for (h in 1:4) if (k[h] > 0) { i <- which(st == h); q <- i[sample.int(length(i), k[h])]; f <- mean(y[q]); r[i] <- f; r[q] <- f + (y[q] - f) * N[h] / k[h] }; r }
  c(A$true, est(adj(A$y)), est(a1j), E$true, est(adj(E$y)), est(e1j))
}
show <- function(label, ...) {
  arg <- list(...); x <- replicate(nsim, do.call(one, arg)); t5 <- qt(.975, S - 1); t25 <- qt(1 - .025 / 2, S - 1); t10 <- qt(.95, S - 1)
  f <- function(tr, e, se, je, jse) sprintf("true %+5.1f  corrected %+5.1f (SE %.1f, cover %.2f)  judge only %+5.1f | detect: .05 %.2f, .025 %.2f | within 10: %.2f, within 5: %.2f",
    100 * mean(tr), 100 * mean(e), 100 * mean(se), mean(abs(e - tr) < t5 * se), 100 * mean(je), mean(abs(e) > t5 * se), mean(abs(e) > t25 * se), mean(abs(e) + t10 * se < .10), mean(abs(e) + t10 * se < .05))
  cat(label, "\n  agreement: ", f(x[1, ], x[2, ], x[3, ], x[4, ], x[5, ]), "\n  age explains:", f(x[6, ], x[7, ], x[8, ], x[9, ], x[10, ]), "\n")
}
set.seed(20261222)
cat("replies coded by people:", H, " simulations:", nsim, "\n")
show("as in the pilot (1 -> 5, 1 -> 25)", .005, .03, .008, .23)
show("weaker (1 -> 3, 1 -> 10)", .005, .017, .008, .08)
show("no difference (3 = 3, 5 = 5)", .017, .017, .04, .04)
