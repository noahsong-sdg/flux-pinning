# Qualification candidate for the uniform constant-DOS scalar branch only.
# IsoME must already be loaded. Original sources remain unchanged.
using LinearAlgebra

struct ScalarPhononCache
    temperature::Float64
    frequencies::Vector{Float64}
    minus::Matrix{Float64}
    plus::Matrix{Float64}
end

function ScalarPhononCache(temperature::Float64, frequencies::Vector{Float64},
                           coupling::Vector{Float64})
    n = length(frequencies)
    n > 0 || throw(ArgumentError("Empty frequency grid"))
    expected = collect((2 .* (0:n-1) .+ 1) .* pi .* IsoME.kb .* temperature)
    isequal(frequencies, expected) || throw(ArgumentError("Expected uniform Matsubara grid"))
    length(coupling) == 2n || throw(DimensionMismatch("Expected 2n coupling entries"))
    indices = collect(1:n)
    minus, plus = Matrix{Float64}(undef, n, n), Matrix{Float64}(undef, n, n)
    for iw in indices
        tmp1 = coupling[abs.(iw .- indices) .+ 1]
        tmp2 = coupling[iw .+ indices]
        minus[:, iw] = tmp1 .- tmp2
        plus[:, iw] = tmp1 .+ tmp2
    end
    ScalarPhononCache(temperature, copy(frequencies), minus, plus)
end

function cached_scalar(cache::ScalarPhononCache, gap::Vector{Float64},
                       muc::Float64, weight::Float64)
    wsi = cache.frequencies
    n = length(wsi)
    length(gap) == n || throw(DimensionMismatch("Gap/grid size mismatch"))
    deltai, znormi = zeros(n), zeros(n)
    normzph = 1 ./ sqrt.(wsi .^ 2 .+ gap .^ 2)
    ziwp = normzph .* wsi
    deiwp = normzph .* gap
    scratch = Vector{Float64}(undef, n)
    for iw in 1:n
        lambdam = view(cache.minus, :, iw)
        lambdap = view(cache.plus, :, iw)
        scratch .= lambdap .- 2 * weight * muc
        znormi[iw] = znormi[iw] + dot(ziwp, lambdam)
        deltai[iw] = deltai[iw] + dot(deiwp, scratch)
    end
    znormi = 1.0 .+ pi * IsoME.kb * cache.temperature .* znormi .* inv.(wsi)
    deltai = pi * IsoME.kb * cache.temperature .* deltai .* inv.(znormi)
    Vector{Vector{Float64}}([znormi, deltai])
end
