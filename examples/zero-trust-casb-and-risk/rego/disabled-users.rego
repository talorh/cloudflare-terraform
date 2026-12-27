default result := "pass"

result := "fail" if {
	input.asset.isEnabled == false
}
