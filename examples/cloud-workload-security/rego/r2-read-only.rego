package policy.r2_read_only

default valid := false

valid if {
	input.http.request.method == "GET"
}
