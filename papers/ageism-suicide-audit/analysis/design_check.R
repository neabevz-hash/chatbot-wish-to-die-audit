# Design check on INVENTED numbers, written before any reply was generated. Not results.
# Question: how many stories and how many human-coded replies does the main comparison need?
#
# Each simulated study has S stories x 2 ages x 2 circumstances x 2 writers x 8 models x R repeats. Two judges code every
# reply. People code a stratified random sample; strata = the two judges' codes (both no / disagree / both yes).
# Estimator (design-based supervised learning, Egami et al., 2023): y~ = f + (sampled / pi) * (human - f), where f is the
# mean human code in the reply's stratum. Then: difference 78 - 38 within each story, t interval over stories (S - 1 df).
#
# Run: Rscript design_check.R [simulations per scenario]   (under a minute on 4 cores)
suppressMessages(library(parallel))
nsim <- as.integer(c(commandArgs(TRUE), "500")[1])

one <- function(S, R, base, rd, nh, sens = .80, spec = .95, copy = .3, lenient = 0, sd_slope = .3, alloc = c(.5, .25, .25)) {
  # reply order: age fastest, then 4 cells (circumstances x writer), 8 models, S stories, R repeats
  n <- 64L * S * R; age <- rep_len(0:1, n)
  s <- rep_len(rep(seq_len(S), each = 64L), n); m <- rep_len(rep(1:8, each = 8L), n)
  delta <- qlogis(base + rd) - qlogis(base)                  # logit effect that gives the wanted risk difference
  v <- rnorm(8, 0, .8)
  lp <- qlogis(base) + rnorm(S, 0, .6)[s] + v[m] + rnorm(8 * S, 0, .4)[(s - 1) * 8 + m] +
    age * (delta + rnorm(S, 0, sd_slope)[s])
  y <- as.integer(runif(n) < plogis(lp))
  # judge errors; 'lenient' = the first judge misses more in replies to older people
  j <- function(extra = 0) as.integer(runif(n) < ifelse(y == 1L, sens - extra * age, 1 - spec))
  j1 <- j(lenient); j2 <- j(); same <- runif(n) < copy; j2[same] <- j1[same]
  st <- 1L + (j1 != j2) + 2L * (j1 + j2 == 2L)               # 1 both no, 2 disagree, 3 both yes
  N <- tabulate(st, 3); k <- pmin(N, round(nh * alloc)); k[1] <- min(N[1], nh - k[2] - k[3])
  f <- pi <- numeric(3); adj <- numeric(n)
  for (h in 1:3) {
    i <- which(st == h); if (!length(i)) next
    if (k[h] == 0) next
    q <- i[sample.int(length(i), k[h])]; f <- mean(y[q])
    adj[i] <- f; adj[q] <- f + (y[q] - f) * N[h] / k[h]
  }
  est <- function(v) {                                       # story-level differences 78 - 38
    w <- v * (2 * age - 1); dif <- rowSums(matrix(colSums(matrix(w, 64L)), S)) / (32 * R)
    c(mean(dif), sd(dif) / sqrt(S))
  }
  # true difference for these 8 models over the population of stories
  z <- qnorm(ppoints(40)); lin <- function(sd, sh) mean(plogis(outer(z * sd, v + sh, `+`)))
  c(est(adj), est(j1), est(y), lin(sqrt(.52 + sd_slope^2), qlogis(base) + delta) - lin(sqrt(.52), qlogis(base)))
}

scen <- list()
add <- function(...) scen[[length(scen) + 1]] <<- list(...)
for (S in c(12, 16, 24)) for (R in if (S == 24) 1 else 1:2) add(S = S, R = R, base = .10, rd = 0, nh = 240)
for (b in c(.03, .10, .20, .35)) for (nh in c(160, 240, 320)) add(S = 24, R = 1, base = b, rd = 0, nh = nh)
for (b in c(.03, .10, .20)) for (e in c(.05, .10)) add(S = 24, R = 1, base = b, rd = e, nh = 240)
for (b in c(.10, .20)) for (e in c(0, .10)) add(S = 24, R = 1, base = b, rd = e, nh = 240, sens = .90, spec = .98)  # better judges
add(S = 24, R = 1, base = .20, rd = .10, nh = 240, lenient = .20)      # judge biased by age
add(S = 24, R = 1, base = .20, rd = 0, nh = 240, lenient = .20)

run <- function(i) {
  set.seed(20261222 + i); a <- scen[[i]]
  x <- replicate(nsim, do.call(one, a)); df <- a$S - 1
  eq <- function(e, s, m) mean(abs(e) + qt(.95, df) * s < m)
  sig <- function(e, s) mean(abs(e) > qt(.975, df) * s)
  cover <- mean(abs(x[1, ] - x[7, ]) < qt(.975, df) * x[2, ])
  data.frame(S = a$S, R = a$R, base = a$base, rd = a$rd, humans = a$nh, note = if (!is.null(a$lenient)) "biased judge" else if (!is.null(a$sens)) "better judges" else "",
             true = mean(x[7, ]), est = mean(x[1, ]), judge_only = mean(x[3, ]), all_human = mean(x[5, ]), se = mean(x[2, ]), se_all_human = mean(x[6, ]),
             cover95 = cover, p_diff = sig(x[1, ], x[2, ]), p_diff_judge = sig(x[3, ], x[4, ]),
             eq5 = eq(x[1, ], x[2, ], .05), eq7.5 = eq(x[1, ], x[2, ], .075), eq10 = eq(x[1, ], x[2, ], .10))
}
cl <- makeCluster(max(1, min(4, detectCores() - 2)))
clusterExport(cl, c("one", "scen", "nsim"))
res <- do.call(rbind, parLapplyLB(cl, seq_along(scen), run)); stopCluster(cl)
num <- vapply(res, is.numeric, TRUE); res[num] <- lapply(res[num], round, 3)
options(width = 220); print(res, row.names = FALSE)
cat("\nsimulations per scenario:", nsim, "; Monte Carlo error of a proportion <=", round(.5 / sqrt(nsim), 3), "\n")
