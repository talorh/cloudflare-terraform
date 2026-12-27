package helpers

is_read if {
	input.http.request.method in {"GET", "HEAD"}
}
