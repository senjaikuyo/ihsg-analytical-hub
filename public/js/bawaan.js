/* Screener bawaan, dipakai Screener dan Ringkasan. */
const RUMUS_BAWAAN = [
    { id: 'ara', nama: 'ARA', rumus: `weekly stoch_k(10, 5) <= 10
and weekly stoch_d(10, 5, 5) <= 20
and weekly stoch_k(10, 5) < weekly stoch_d(10, 5, 5)
and weekly sma(50) > weekly sma(20)
and weekly sma(20) > weekly sma(100)
and weekly sma(100) > weekly sma(5)
and weekly close < weekly sma(5)` },
    { id: 'screener-2', nama: 'Screener 2', rumus: `prev close < prev open*0.97
and open < prev close
and close > prev close+(prev open- prev close)/2
and value > 1b
and price > 60
and price < 500
and code not contains "_"` },
    { id: 'stoch-murah', nama: 'Stochastic slow murah', rumus: `prev weekly stoch_k(10, 5) <= prev weekly stoch_d(10, 5, 5)
and weekly stoch_k(10, 5) >= weekly stoch_d(10, 5, 5)
and (weekly stoch_k(10, 5) <= 25 or weekly stoch_d(10, 5, 5) <= 25)
and weekly volume > 100000` },
    { id: 'volume-meledak', nama: 'Volume meledak', rumus: `volume > 3 * sma("volume", 20)
and close > prev close
and value > 5b` },
    { id: 'golden-cross', nama: 'Golden cross 5/20', rumus: `prev sma(5) <= prev sma(20)
and sma(5) > sma(20)
and value > 5b` }
];
