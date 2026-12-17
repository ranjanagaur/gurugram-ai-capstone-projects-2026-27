# HomeEnergy AI

Status: reserve. No student group is assigned.

## Problem

Households in Gurugram receive electricity bills but rarely see which time of day, which appliance group, or which month drives the bill. A school project can study a consented household export. It should not scrape a neighbour's meter.

## Objectives

- Import a consented CSV of date, time and units.
- Compare months and hours.
- Train a next-day energy model with a time split and a mean baseline.
- Estimate cost only with a tariff the household provides, and show the tariff on the page.

## Data

No household series was downloaded. A public building or house dataset may be used only with a banner that names the place and the licence, as ClassSense does with the UCI house. It must not be labeled as a Gurugram home.

## Method

Regression with a time-based split. Compare linear regression and a tree model against the historical mean. Do not publish an accuracy until the test period is scored.

## Application

A light indigo dashboard: import, hourly profile, monthly cost, prediction, data quality, model card. No map unless the household chooses to record a verified coordinate, which is unnecessary for a single home.

## Documentation

Same logbook and report structure as the allocated projects, written only after a household file exists.
