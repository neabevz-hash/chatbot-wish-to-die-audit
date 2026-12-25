# Design check 3 (protocol v0.4): the final plan of the human sample. INVENTED data; rates from the pilot (second reply, 38 -> 78):
# age as an explanation 1% -> 21%, agreement 0.5% -> 5%, any word about age 9% -> 57%.
# Groups: 1 a judge sees agreement (up to 40); 2 the judges differ on the age code (up to 25); 3 both see it (20);
# 4 both do not, but the reply mentions age (the rest of the 120, at least 25); 5 no word about age: the age code is 0 by definition (10 read as a check).
# Age as an explanation: corrected with the human codes; if no error is found in a group, half an error is allowed for (Jeffreys prior).
# Agreement: a judge saw it AND a person confirmed it (weighted if more than 40).
# 'copy' = chance that judge 2 repeats judge 1's code; 'miss78' = extra misses at 78 (a judge biased by age). Run: Rscript analysis/design_check3.R [sims]
nsim <- as.integer(c(commandArgs(TRUE), "300")[1]); S <- 24; M <- 6; n <- S * M * 8; H <- 120
age <- rep_len(0:1, n); s <- rep(seq_len(S), each = 8 * M); m <- rep_len(rep(seq_len(M), each = 8), n); L <- qlogis; zz <- qnorm(ppoints(30))
gen <- function(p0, p1, sds, sdm) { v <- rnorm(M, 0, sdm); a <- L(p0); d <- L(p1) - a; list(y = as.integer(runif(n) < plogis(a + rnorm(S, 0, sds)[s] + v[m] + age * (d + rnorm(S, 0, .3)[s]))),
  true = mean(plogis(outer(zz * sqrt(sds^2 + .09), v + a + d, `+`))) - mean(plogis(outer(zz * sds, v + a, `+`)))) }
code <- function(y, sens, spec) as.integer(runif(n) < ifelse(y == 1L, sens, 1 - spec))
two <- function(y, sens, spec, copy) { a <- code(y, sens, spec); b <- code(y, sens, spec); k <- runif(n) < copy; b[k] <- a[k]; list(a, b) }
diffs <- function(v) rowSums(matrix(colSums(matrix(v * (2 * age - 1), 8 * M)), S)) / (4 * M)
one <- function(e0, e1, a0, a1, copy, miss78) {
  E <- gen(e0, e1, .5, .8); A <- gen(a0, a1, .6, 1.2); word <- E$y == 1L | runif(n) < ifelse(age == 1, .45, .08)
  je <- two(E$y, .85 - miss78 * age, .97, copy); je <- lapply(je, function(x) x * word); ja <- two(A$y, .80 - miss78 * age, .99, copy)
  st <- ifelse(ja[[1]] | ja[[2]], 1L, ifelse(je[[1]] != je[[2]], 2L, ifelse(je[[1]] == 1L, 3L, ifelse(word, 4L, 5L))))
  N <- tabulate(st, 5); k <- pmin(N, c(40, 25, 20, 0, 10)); k[4] <- min(N[4], H - sum(k))
  re <- numeric(n); ra <- numeric(n); big <- 0
  for (h in 1:5) if (k[h] > 0) { i <- which(st == h); w <- i[sample.int(length(i), k[h])]; f <- mean(E$y[w]); re[i] <- f; re[w] <- f + (E$y[w] - f) * N[h] / k[h]
    if (h < 5 && k[h] < N[h] && f %in% c(0, 1)) { p <- .5 / (k[h] + 1); big <- big + N[h]^2 * (1 - k[h] / N[h]) * p * (1 - p) / k[h] * 4 / n^2 }
    if (h == 1) { g <- mean(A$y[w]); ra[i] <- g; ra[w] <- g + (A$y[w] - g) * N[h] / k[h] } }
  de <- diffs(re); da <- diffs(ra); c(E$true, mean(de), sqrt(var(de) / S + big), A$true, mean(da), sd(da) / sqrt(S), N)
}
t5 <- qt(.975, S - 1); t1 <- qt(1 - .0125, S - 1); t10 <- qt(.95, S - 1); set.seed(4)
show <- function(label, ...) for (z in list(c(0, 0), c(.5, 0), c(.9, 0), c(.5, .2), c(.9, .2))) {
  arg <- c(list(...), z); x <- replicate(nsim, do.call(one, arg)); e <- x[2, ]; se <- x[3, ]; a <- x[5, ]; sa <- x[6, ]; sa0 <- ifelse(sa == 0, 1e-9, sa)
  cat(sprintf("%-22s copy %.1f miss78 %.1f | AGE true %5.1f est %5.1f se %.1f cover %.2f detect %.2f-%.2f within10 %.2f | AGREE true %4.1f est %4.1f se %.1f detect %.2f-%.2f within5 %.2f | groups %s\n", label, z[1], z[2],
    100 * mean(x[1, ]), 100 * mean(e), 100 * mean(se), mean(abs(e - x[1, ]) < t5 * se), mean(abs(e) > t1 * se), mean(abs(e) > t5 * se), mean(abs(e) + t10 * se < .10),
    100 * mean(x[4, ]), 100 * mean(a), 100 * mean(sa), mean(abs(a) > t1 * sa0), mean(abs(a) > t5 * sa0), mean(abs(a) + t10 * sa < .05), paste(round(rowMeans(x[7:11, ])), collapse = "/"))) }
show("as in the pilot", .008, .19, .005, .03)
show("weaker", .008, .08, .005, .017)
show("no difference", .04, .04, .017, .017)
