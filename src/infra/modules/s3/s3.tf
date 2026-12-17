resource "aws_s3_bucket" "claims" {
  bucket = "${var.project}-${var.env}-claims"
}

resource "aws_s3_bucket_versioning" "claims" {
  bucket = aws_s3_bucket.claims.id

  versioning_configuration {
    status = "Enabled"
  }
}
