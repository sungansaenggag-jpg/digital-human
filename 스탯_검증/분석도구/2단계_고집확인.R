# 2단계 보조 계산: 고집 칸의 오메가가 낮은 원인 확인
# 쓰는 법: Rscript 2단계_고집확인.R <스탯_검증 폴더>
# 고집에 넣은 문항 중 "Stick to my chosen path"(q_1748)는 서브에이전트가 끈기로 넣었고,
# 2요인 분석에서도 따로 떨어졌다. 이 문항을 뺐을 때와 끈기로 옮겼을 때를 본다(대응표 자체는 바꾸지 않음).
suppressPackageStartupMessages(library(psych))
base <- commandArgs(trailingOnly = TRUE)[1]
om <- function(r) { l <- as.numeric(suppressWarnings(fa(r, 1, fm = "minres"))$loadings); sum(l)^2 / (sum(l)^2 + sum(1 - l^2)) }
for (tag in c("sapa_2013", "sapa_2015")) {
  p <- file.path(base, "자료_원본", tag, "data.tab")
  sep <- if (grepl("\t", readLines(p, 1))) "\t" else ","
  d <- read.table(p, header = TRUE, sep = sep, quote = "\"", check.names = FALSE, comment.char = "")
  s <- c(q_139 = 1, q_141 = 1, q_477 = 1, q_134 = -1, q_1748 = 1)
  g <- c(q_930 = 1, q_665 = -1, q_1754 = -1, q_1563 = -1, q_1458 = 1, q_491 = 1)
  X <- d[, c(names(s), names(g))]
  r <- cor(X, use = "pairwise.complete.obs"); ss <- c(s, g); r <- r * outer(ss, ss)
  k4 <- c("q_139", "q_141", "q_477", "q_134"); k3 <- c("q_139", "q_141", "q_477")
  g7 <- c(names(g), "q_1748")
  cat(tag, ": 고집 5문항", round(om(r[names(s), names(s)]), 2),
      "/ q_1748 뺀 4문항", round(om(r[k4, k4]), 2),
      "/ q_134도 뺀 3문항", round(om(r[k3, k3]), 2),
      "/ 끈기 6문항", round(om(r[names(g), names(g)]), 2),
      "/ 끈기 + q_1748", round(om(r[g7, g7]), 2), "\n")
  cat("   q_1748과 끈기 문항 평균 상관", round(mean(r["q_1748", names(g)]), 2),
      ", 고집 나머지 문항 평균 상관", round(mean(r["q_1748", k4]), 2), "\n")
}
