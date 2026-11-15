# 2단계 겹침 판정 계산
# 쓰는 법: Rscript 2단계_겹침.R <스탯_검증 폴더>
# 입력: 분석도구/2단계_대응.csv(칸, 문항, 방향), 자료_원본/sapa_2013, 자료_원본/sapa_2015, 자료_원본/icar
# 출력: 결과/2단계_계산/ 아래 표(csv). 보고서(결과/2단계_겹침판정.md)는 이 표를 보고 사람이 쓴다.
#
# 판정 기준(숫자를 보기 전에 정함, README 2단계 계획):
#   측정 오차를 걷어 낸 상관 |r| >= .90 또는 UVA가 두 칸 문항 대부분을 중복으로 잡음 -> 사실상 같음
#   .70 ~ .90 -> 강하게 겹침, .70 미만 -> 구별됨
#   칸 내부 오메가 < .60 -> 칸 안에 두 성질이 섞였을 수 있음
#   문항이 3개 미만인 칸은 계산하지 않는다(대응 약함/없음)

suppressPackageStartupMessages({ library(psych); library(EGAnet) })
args <- commandArgs(trailingOnly = TRUE)
base <- if (length(args)) args[1] else "."
out <- file.path(base, "결과", "2단계_계산")
dir.create(out, recursive = TRUE, showWarnings = FALSE)

map <- read.csv(file.path(base, "분석도구", "2단계_대응.csv"), fileEncoding = "UTF-8", check.names = FALSE)
n_items <- table(map[["칸"]])
cells <- names(n_items)[n_items >= 3]
weak <- names(n_items)[n_items < 3]
map <- map[map[["칸"]] %in% cells, ]
items <- map[["문항"]]
sign <- setNames(map[["방향"]], items)

read_sapa <- function(path) {
  first <- readLines(path, n = 1, encoding = "UTF-8")
  sep <- if (grepl("\t", first)) "\t" else ","
  d <- read.table(path, header = TRUE, sep = sep, quote = "\"", na.strings = c("NA", ""),
                  check.names = FALSE, comment.char = "", stringsAsFactors = FALSE)
  d[, intersect(items, names(d))]
}

# 방향을 맞춘 문항 상관 행렬(역문항은 부호를 뒤집는다)
item_r <- function(X) {
  X <- as.matrix(X)
  r <- cor(X, use = "pairwise.complete.obs")
  s <- sign[colnames(r)]
  r * outer(s, s)
}

omega_t <- function(r) {
  f <- suppressWarnings(fa(r, nfactors = 1, fm = "minres"))
  l <- as.numeric(f$loadings)
  sum(l)^2 / (sum(l)^2 + sum(1 - l^2))
}

run_sapa <- function(tag) {
  X <- read_sapa(file.path(base, "자료_원본", tag, "data.tab"))
  miss <- setdiff(items, colnames(X))
  if (length(miss)) cat(tag, "없는 문항:", miss, "\n")
  X <- X[, intersect(items, colnames(X))]
  X <- X[rowSums(!is.na(X)) > 0, ]
  pn <- crossprod(!is.na(as.matrix(X)))
  r <- item_r(X)
  m <- map[map[["문항"]] %in% colnames(r), ]
  keys <- lapply(split(m[["문항"]], m[["칸"]]), identity)

  # 칸 사이 상관: 겹치는 문항이 없으니 scoreOverlap의 원상관과 알파로 직접 보정한다
  so <- scoreOverlap(keys, r, correct = TRUE)
  raw <- so$cor
  rel <- if (is.matrix(so$alpha)) so$alpha[1, ] else so$alpha
  dis <- raw / sqrt(outer(rel, rel))
  diag(dis) <- 1

  om <- sapply(names(keys), function(k) omega_t(r[keys[[k]], keys[[k]]]))
  split2 <- lapply(names(keys)[om < .60 & lengths(keys) >= 4], function(k) {
    f <- suppressWarnings(fa(r[keys[[k]], keys[[k]]], nfactors = 2, fm = "minres", rotate = "oblimin"))
    data.frame(칸 = k, 문항 = keys[[k]], F1 = round(f$loadings[, 1], 2), F2 = round(f$loadings[, 2], 2))
  })

  # UVA: 문항 사이 가중 위상 중첩(wTO). 줄이지 않고 값만 본다
  nh <- round(median(pn[upper.tri(pn)]))
  u <- UVA(data = r, n = nh, cut.off = 0.25, reduce = FALSE, verbose = FALSE)
  if (!is.null(u$wto$matrix)) {
    w <- abs(as.matrix(u$wto$matrix))
  } else {
    pw <- u$wto$pairwise
    v <- setdiff(names(pw), c("node_i", "node_j"))[1]
    w <- matrix(0, ncol(r), ncol(r), dimnames = dimnames(r))
    w[cbind(pw$node_i, pw$node_j)] <- abs(pw[[v]])
    w <- pmax(w, t(w))
  }
  if (tag == "sapa_2013") cat("UVA wto 구조:", paste(names(u$wto), collapse = ","), "/ 0.25 넘는 문항쌍", sum(w[upper.tri(w)] >= .25), "\n")
  cp <- combn(names(keys), 2)
  uva <- do.call(rbind, lapply(seq_len(ncol(cp)), function(j) {
    a <- keys[[cp[1, j]]]; b <- keys[[cp[2, j]]]
    sub <- w[a, b, drop = FALSE]
    hit <- sub >= 0.25
    data.frame(칸1 = cp[1, j], 칸2 = cp[2, j], 중복쌍 = sum(hit),
               칸1비율 = round(mean(rowSums(hit) > 0), 2), 칸2비율 = round(mean(colSums(hit) > 0), 2),
               wto최대 = round(max(sub), 3))
  }))

  # EGA: 칸 단위 원상관으로 차원 구조
  e <- EGA(data = raw, n = nh, plot.EGA = FALSE, verbose = FALSE)
  ega <- data.frame(칸 = names(e$wc), 차원 = as.integer(e$wc))

  write.csv(round(dis, 3), file.path(out, paste0(tag, "_보정상관.csv")), fileEncoding = "UTF-8")
  write.csv(round(raw, 3), file.path(out, paste0(tag, "_원상관.csv")), fileEncoding = "UTF-8")
  write.csv(data.frame(칸 = names(om), 문항수 = lengths(keys)[names(om)], 오메가 = round(om, 2),
                       알파 = round(rel[names(om)], 2)), file.path(out, paste0(tag, "_오메가.csv")),
            row.names = FALSE, fileEncoding = "UTF-8")
  if (length(split2)) write.csv(do.call(rbind, split2), file.path(out, paste0(tag, "_섞임의심.csv")),
                                row.names = FALSE, fileEncoding = "UTF-8")
  write.csv(uva, file.path(out, paste0(tag, "_UVA.csv")), row.names = FALSE, fileEncoding = "UTF-8")
  write.csv(ega, file.path(out, paste0(tag, "_EGA.csv")), row.names = FALSE, fileEncoding = "UTF-8")
  cat(tag, ": 응답자", nrow(X), "명, 문항", ncol(X), "개, 칸", length(keys),
      "개, 짝별 응답 수 중앙값", nh, ", 최소", min(pn[upper.tri(pn)]), ", EGA 차원", e$n.dim, "\n")
  invisible(list(dis = dis, om = om, n = nh))
}

run_icar <- function() {
  X <- read.csv(file.path(base, "자료_원본", "icar", "data.csv"), check.names = FALSE)
  X <- X[, grepl("^(LN|VR|MR|R3D)\\.", names(X))]
  grp <- sub("\\..*", "", names(X))
  keys <- split(names(X), grp)
  r <- cor(X, use = "pairwise.complete.obs")
  so <- scoreOverlap(keys, r, correct = TRUE)
  rel <- if (is.matrix(so$alpha)) so$alpha[1, ] else so$alpha
  dis <- so$cor / sqrt(outer(rel, rel)); diag(dis) <- 1
  pn <- crossprod(!is.na(as.matrix(X)))
  write.csv(round(dis, 3), file.path(out, "icar_보정상관.csv"), fileEncoding = "UTF-8")
  write.csv(data.frame(묶음 = names(rel), 문항수 = lengths(keys)[names(rel)], 알파 = round(rel, 2)),
            file.path(out, "icar_알파.csv"), row.names = FALSE, fileEncoding = "UTF-8")
  cat("icar: 응답자", nrow(X), "명, 짝별 응답 수 중앙값", median(pn[upper.tri(pn)]), "\n")
}

cat("계산하는 칸", length(cells), "개 / 문항 3개 미만이라 빼는 칸:", paste(weak, collapse = ", "), "\n")
a <- run_sapa("sapa_2013")
b <- run_sapa("sapa_2015")
run_icar()
