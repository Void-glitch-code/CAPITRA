CREATE INDEX idx_instruments_exchange_symbol
ON instruments (exchange_id, symbol);

CREATE INDEX idx_quotes_instrument_observed
ON market_quotes (instrument_id, observed_at DESC);

CREATE INDEX idx_price_bars_instrument_time
ON price_bars (instrument_id, timeframe, interval_start DESC);

CREATE INDEX idx_orders_portfolio_created
ON orders (portfolio_id, created_at DESC);

CREATE INDEX idx_ledger_portfolio_created
ON ledger_transactions (portfolio_id, created_at DESC);

CREATE INDEX idx_snapshots_portfolio_time
ON portfolio_snapshots (portfolio_id, captured_at DESC);