"""No scheduled jobs.

Discovery is deliberately started on demand from the Scout panel. Keeping this
module importable avoids breaking existing worker startup scripts while making
the absence of a fixed schedule explicit.
"""
