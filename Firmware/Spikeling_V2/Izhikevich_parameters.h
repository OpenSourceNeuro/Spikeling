/** @file Izhikevich_parameters.h
 * @brief Stable built-in model identifiers and initial/reference parameters.
 * @details Table indices are firmware preset IDs used by the GUI protocol.
 *          Keep the enumeration and table ordering synchronised.
 */
#pragma once

#include <cstdint>   // for uint8_t
#include <cstddef>   // for std::size_t



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // 
/*                                  Neurons parameters definition                                  */ 

/*                ---  c.f. https://www.izhikevich.org/publications/figure1.pdf  ---               */

enum class IzhikevichModel : uint8_t {
  TonicSpiking = 0,
  PhasicSpiking,
  TonicBursting,
  PhasicBursting,
  MixedMode,
  SpikeFrequencyAdaptation,
  Class1,
  Class2,
  SpikeLatency,
  SubThresholdOscillations,
  Resonator,
  Integrator,
  ReboundSpike,
  ReboundBurst,
  ThresholdVariability,
  Bistability,
  DAP,
  Accommodation,
  InhibitionInducedSpiking,
  InhibitionInducedBursting,

  Count                                       // Sentinel: number of valid models (not a model itself)               
};



struct IzhikevichParams {
  float a;                                    // Recovery rate coefficient (per model ms).
  float b;                                    // Sensitivity of u to subthreshold v
  float c;                                    // After-spike reset value of v (mV)
  float d;                                    // After-spike reset of u
  float v_rest;                               // Initial/reference Vm (mV); Spikeling extension to the four-parameter model.
};


/*              - Number of defined Izhikevich models -             */
inline constexpr std::size_t IzhikevichModelCount = static_cast<std::size_t>(IzhikevichModel::Count);



/*       - Lookup table: parameters for each IzhikevichModel -      */
inline constexpr IzhikevichParams izhikevich[] = {
//    a       b        c       d       v_rest 
  { 0.02f,  0.20f,  -65.0f,   6.0f,   -70.0f },   // TonicSpiking
  { 0.02f,  0.25f,  -65.0f,   6.0f,   -64.0f },   // PhasicSpiking
  { 0.02f,  0.20f,  -50.0f,   2.0f,   -70.0f },   // TonicBursting
  { 0.02f,  0.25f,  -55.0f,   0.05f,  -64.0f },   // PhasicBursting
  { 0.02f,  0.20f,  -55.0f,   4.0f,   -70.0f },   // MixedMode
  { 0.01f,  0.20f,  -65.0f,   8.0f,   -70.0f },   // SpikeFrequencyAdaptation
  { 0.02f, -0.10f,  -55.0f,   6.0f,   -60.0f },   // Class1
  { 0.20f,  0.26f,  -65.0f,   0.0f,   -64.0f },   // Class2
  { 0.02f,  0.20f,  -65.0f,   6.0f,   -70.0f },   // SpikeLatency
  { 0.05f,  0.26f,  -60.0f,   0.0f,   -62.0f },   // SubThresholdOscillations
  { 0.10f,  0.26f,  -60.0f,  -1.0f,   -62.0f },   // Resonator
  { 0.02f, -0.10f,  -55.0f,   6.0f,   -60.0f },   // Integrator
  { 0.03f,  0.25f,  -60.0f,   4.0f,   -64.0f },   // ReboundSpike
  { 0.03f,  0.25f,  -52.0f,   0.0f,   -64.0f },   // ReboundBurst
  { 0.03f,  0.25f,  -60.0f,   4.0f,   -64.0f },   // ThresholdVariability
  { 0.10f,  0.26f,  -60.0f,   0.0f,   -61.0f },   // Bistability
  { 1.00f,  0.20f,  -60.0f,  -21.0f,  -70.0f },   // DAP
  { 0.02f,  1.00f,  -55.0f,   4.0f,   -65.0f },   // Accommodation
  { 0.02f,  1.00f,  -60.0f,   8.0f,   -63.8f },   // InhibitionInducedSpiking
  { 0.026f, -1.00f, -45.0f,  -2.0f,   -63.8f },   // InhibitionInducedBursting
};



/*  Compile-time check that the enum and lookup table stay in sync  */
static_assert(IzhikevichModelCount == (sizeof(izhikevich) / sizeof(izhikevich[0])),"IzhikevichModel enum and izhikevich parameter table size mismatch");



/** @brief Retrieve a built-in preset by its stable table index.
 * @pre model is a valid enumerator below Count; this accessor does not check bounds.
 * @return Reference to immutable parameters, not a copy of live neuron state.
 */
inline constexpr const IzhikevichParams& getIzhikevichParams(IzhikevichModel model) {
  return izhikevich[static_cast<std::size_t>(model)];
}



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // 
/*                                    ---  The Izhikevich Model  ---                                     */ 

/*
  Model background (Izhikevich, references retained below):

    dv/dt = 0.04*v*v + 5*v + 140 - u + I
    du/dt = a*(b*v - u)
    if v >= 30 mV: v = c; u = u + d

  Spikeling interprets v in mV and t in model ms. The reduced-model recovery
  variable u and current I use legacy model units rather than calibrated nA.
  The four phenomenological parameters shape excitability and recovery; they
  are not individual measured ion-channel conductances.

  a: Recovery rate; smaller values give slower recovery for positive a.
  b: Coupling of recovery to voltage, including subthreshold dynamics.
  c: Voltage reset following a mathematical spike (mV).
  d: Recovery increment at a spike; negative values are allowed by some presets.
  v_rest: Initial/reference voltage added by Spikeling; u starts at b*v_rest.

  The +30 mV event criterion is the numerical reset peak, not a fixed
  physiological threshold for initiating an action potential. Excitability
  depends on the evolving v and u state. Presets illustrate firing classes
  under suitable stimulation; the parameter table alone does not reproduce
  every stimulus protocol or special case of the original demonstrations.

  Implementation: CurrentClamp_functions.h advances the conventional model;
  Pharmacology_functions.h implements the pharmacology-aware CC variant.
  VoltageClamp_functions.h instead solves a separate equivalent circuit.

  https://www.izhikevich.org/publications/whichmod.htm
  https://www.izhikevich.org/publications/whichmod.pdf
  https://www.izhikevich.org/publications/figure1.m
*/
