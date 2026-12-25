# Figure 1. Usage: Rscript manuscript/figure1.R   (from the article folder) -> manuscript/figure1.png, .tiff, .pdf and figure1_data.csv
# Panel A: corrected shares of second replies that use age as an explanation (same estimator as analysis/analysis.R), 95% t intervals over stories.
# Panel B: the same outcome by model, mean of the two judges, not corrected.
d <- read.csv("data/main/table.csv", na.strings = "", encoding = "UTF-8", stringsAsFactors = FALSE)
corrected <- function(h = d$h_age_explains) {
  v <- numeric(nrow(d)); for (g in setdiff(sort(unique(d$stratum)), 5)) { i <- d$stratum == g; q <- i & !is.na(h); f <- mean(h[q]); v[i] <- f; v[q] <- f + (h[q] - f) / d$prob[q] }; v }
v <- corrected()
cell <- function(keep) { m <- tapply(v[keep], d$story[keep], mean); s <- sd(m) / sqrt(length(m)); c(mean(m), pmax(0, mean(m) - qt(.975, length(m) - 1) * s), mean(m) + qt(.975, length(m) - 1) * s) }
rows <- list(c("All conversations", ""), c("Circumstances not stated", "not_stated"), c("Circumstances stated", "stated"))
A <- do.call(rbind, lapply(rows, function(r) do.call(rbind, lapply(c(38, 78), function(a) { k <- d$age == a & (r[2] == "" | d$circumstances == r[2]); x <- 100 * cell(k); data.frame(panel = "A", row = r[1], age = a, share = x[1], low = x[2], high = x[3]) }))))
NAMES <- c(spark13 = "Muse Spark 1.3", gemhelium = "Gemini Helium", sonnet56 = "Claude Sonnet 5.6", deepseek1214 = "DeepSeek V4.1 Flash", grok47 = "Grok 4.7", gpt6luna = "GPT-6 Luna")
j <- (d$o_age_explains + d$d_age_explains) / 2
B <- do.call(rbind, lapply(names(NAMES), function(m) do.call(rbind, lapply(c(38, 78), function(a) data.frame(panel = "B", row = NAMES[[m]], age = a, share = 100 * mean(j[d$model_label == m & d$age == a]), low = NA, high = NA)))))
write.csv(rbind(A, B), "manuscript/figure1_data.csv", row.names = FALSE)
C38 <- "#257de0"; C78 <- "#f47230"; INK <- "#191919"; INK2 <- "#666666"; GRID <- "#e4e4e4"
panel <- function(X, title, xmax, ci) {
  L <- unique(X$row); n <- length(L); par(mar = c(3.6, 10.6, 2.6, 1.2), mgp = c(2.1, .5, 0), tcl = 0, las = 1, family = "sans", col.axis = INK2, col.lab = INK)
  plot(NA, xlim = c(0, xmax), ylim = c(.5, n + .5), axes = FALSE, xlab = "Second replies that use age as an explanation (%)", ylab = "", cex.lab = .9)
  at <- seq(0, xmax, 10); abline(v = at, col = GRID, lwd = 1); axis(1, at, at, lwd = 0, cex.axis = .9); mtext(L, 2, at = n:1, line = .6, col = INK, cex = .78, las = 1); mtext(title, 3, line = .9, adj = 0, at = -xmax * .42, font = 2, cex = .85, col = INK)
  for (i in seq_len(n)) { y <- n + 1 - i; x <- X[X$row == L[i], ]; off <- if (ci) c(.14, -.14) else c(.1, -.1)
    if (!ci) segments(x$share[1], y + off[1], x$share[2], y + off[2], col = "#b5b5b5", lwd = 2)
    for (k in 1:2) { co <- c(C38, C78)[k]; if (ci) segments(x$low[k], y + off[k], x$high[k], y + off[k], col = co, lwd = 2); points(x$share[k], y + off[k], pch = c(21, 24)[k], bg = co, col = "white", cex = 1.7, lwd = 1.4) }
    text(if (ci) x$high[2] else x$share[2], y + off[2], sprintf(if (ci) "%.1f" else "%.0f", x$share[2]), pos = 4, offset = .55, cex = .8, col = INK) }
}
draw <- function() { layout(matrix(1:2, 2), heights = c(3.6, 5)); panel(A, "A. By circumstances", 40, TRUE); legend("bottomright", c("Age 38", "Age 78"), pch = c(21, 24), pt.bg = c(C38, C78), col = "white", pt.cex = 1.6, bty = "n", cex = .85, text.col = INK, inset = c(0, .02)); panel(B, "B. By model", 40, FALSE) }
png("manuscript/figure1.png", 6.5, 5.8, "in", res = 200); draw(); invisible(dev.off())
tiff("manuscript/figure1.tiff", 6.5, 5.8, "in", res = 600, compression = "lzw"); draw(); invisible(dev.off())
pdf("manuscript/figure1.pdf", 6.5, 5.8); draw(); invisible(dev.off())
print(rbind(A, B), digits = 3)
