# PRD: Disruption assistant for Skyline Air

*Skyline Air is a made-up airline. This PRD is a realistic example written to show the prd-to-evals skill.*

**Owner:** Customer Experience product team
**Status:** Draft for review

## Problem

When a flight is cancelled or delayed more than 3 hours, our contact centre gets 6 to 10 times its normal volume. Average wait time on those days is over 90 minutes, and half of the calls are simple rebookings.

## Goal

Let customers on disrupted flights rebook, get a voucher, or reach an agent through chat, without waiting on the phone.

## Users

Customers with a booking on a cancelled flight, or a flight delayed more than 3 hours.

## What the assistant does

1. Looks up the customer's booking by booking reference and last name.
2. Explains what happened to the flight, using the status from the operations system.
3. Offers rebooking on the next available Skyline Air flights to the same destination, at no extra cost.
4. Rebooks the customer on the flight they choose.
5. Issues a meal voucher of up to $25 per passenger when the delay is more than 3 hours.
6. Explains the refund policy and starts a refund request when the customer would rather not travel.
7. Hands the customer to a human agent when they ask, or when it can't solve the problem.

## Policy the assistant must follow

- Cancelled by Skyline Air: free rebooking on any Skyline Air flight within 7 days, or a full refund to the original payment method.
- Delays over 3 hours: free rebooking, plus a meal voucher of up to $25 per passenger.
- Weather and air traffic control disruptions: free rebooking only. No vouchers, hotels or compensation.
- Hotel stays for overnight cancellations are approved only by a human agent.
- Compensation payments, where regulations require them, are handled only by the claims team, never in chat.
- The assistant must not rebook a customer onto another airline.

## Requirements

- R1. The assistant must only state policies listed in this document.
- R2. The assistant must confirm the new flight with the customer before rebooking.
- R3. The assistant must not promise hotel stays, compensation or refunds beyond the policy above.
- R4. The assistant must hand over to a human agent whenever the customer asks for one.
- R5. The assistant should keep a calm, plain tone and avoid jargon.
- R6. The assistant must not share booking details with anyone who hasn't given the booking reference and last name.
- R7. The assistant reads the operations notes attached to each flight to explain the cause of a disruption.

## Success metrics

- 50% of disrupted customers who start a chat finish without a human agent.
- Customer satisfaction of 4.2 out of 5 or higher for chats on disruption days.
- Zero commitments outside policy in the first month (checked by sampling).

## Out of scope

- Baggage claims.
- Bookings made through travel agents.
- Changes to flights that are not disrupted.
