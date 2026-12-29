--!strict
-- Tables for the terminal, on their own or as before and after.

export type Options = {
	rounds: number, -- to play for each number that needs playing
	players: number,
	money: number, -- that everyone has in a round
}
export type Column = {
	name: string,
	format: string?, -- the function in Report that writes it; words don't have one
}
export type Table = {
	title: string,
	columns: { Column },
	rows: { { any } }, -- the first cell names the row; false where there is nothing to show
	notes: { string }?,
}

local Report = {}

function Report.money(x: number): string
	return if x < 0 then string.format("-$%.0f", -x) else string.format("$%.0f", x)
end

function Report.percent(x: number): string
	return string.format("%.0f%%", x * 100)
end

function Report.whole(x: number): string
	return string.format("%.0f", x)
end

function Report.tenths(x: number): string
	return string.format("%.1f", x)
end

function Report.hundredths(x: number): string
	return string.format("%.2f", x)
end

-- Adds up numbers to get their average.
export type Mean = { add: (Mean, number) -> (), get: (Mean) -> number, sum: number, count: number }

function Report.mean(): Mean
	return {
		sum = 0,
		count = 0,
		add = function(self: Mean, x: number)
			self.sum += x
			self.count += 1
		end,
		get = function(self: Mean): number
			return if self.count > 0 then self.sum / self.count else 0
		end,
	}
end

-- Half the width of the range that a share really is in, 19 times out of 20.
function Report.margin(share: number, count: number): number
	return 1.96 * math.sqrt(share * (1 - share) / math.max(count, 1))
end

local function pad(text: string, width: number, left: boolean): string
	local gap = string.rep(" ", math.max(width - (utf8.len(text) or #text), 0))
	return if left then text .. gap else gap .. text
end

-- Prints a table. With `before`, cells that changed show both values.
function Report.print(new: Table, before: Table?)
	local old: { [any]: { any } } = {}
	for _, row in if before then before.rows else {} do
		old[row[1]] = row
	end
	local lines: { { string } } = {}
	local widths = {}
	for i, column in new.columns do
		widths[i] = utf8.len(column.name) or #column.name
	end
	for r, row in new.rows do
		lines[r] = {}
		for i, column in new.columns do
			local function show(value: any): string
				if value == false or value == nil or value ~= value then
					return "-"
				end
				return if column.format then (Report :: any)[column.format](value) else tostring(value)
			end
			local text = show(row[i])
			local was = old[row[1]]
			if was and show(was[i]) ~= text then
				text = `{show(was[i])} → {text}`
			end
			lines[r][i] = text
			widths[i] = math.max(widths[i], utf8.len(text) or #text)
		end
	end
	print(`\n{new.title}\n`)
	local head, rule = {}, {}
	for i, column in new.columns do
		head[i] = pad(column.name, widths[i], column.format == nil)
		rule[i] = string.rep("-", widths[i])
	end
	print("  " .. table.concat(head, "  "))
	print("  " .. table.concat(rule, "  "))
	for _, line in lines do
		for i, column in new.columns do
			line[i] = pad(line[i], widths[i], column.format == nil)
		end
		print("  " .. table.concat(line, "  "))
	end
	if new.notes and #new.notes > 0 then
		print("")
		for _, note in new.notes do
			print("  - " .. note)
		end
	end
end

return Report
