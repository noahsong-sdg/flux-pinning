# Exact unchanged InputParser! console lifecycle, without parsing/regridding inputs.
function native_console(inp,log)
    console=IsoME.initOutputTable(inp)
    console=IsoME.formatTableHeader(console)
    console=IsoME.printStartMessage(console,inp,log)
    return console
end
