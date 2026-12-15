using System;
using System.Collections.Generic;
using Mafi.Base;
using Mafi.Collections.ImmutableCollections;
using Mafi.Core.Audio;
using Mafi.Core.Factory.Machines;
using Mafi.Core.Mods;
using Mafi.Core.Prototypes;

namespace RecursiveIndustry;

internal static class InheritedSounds
{
    internal static MachineProto WithAssemblerSound(this MachineProto machine, ProtoRegistrator registrator) =>
        machine.WithSoundsFrom(registrator, Ids.Machines.AssemblyRoboticT1);

    internal static T WithSoundsFrom<T>(this T entity, ProtoRegistrator registrator, Proto.ID source) where T : Proto
    {
        var rows = new List<SoundBinding>();
        foreach (SoundBindingsProto table in registrator.PrototypesDb.All<SoundBindingsProto>())
            foreach (SoundBinding binding in table.Bindings)
                if (StringComparer.Ordinal.Equals(binding.EntityId, source.Value))
                    rows.Add(new SoundBinding(entity.Id.Value, binding.Role, binding.SoundId, rows.Count + 1));
        if (rows.Count > 0)
        {
            var id = new Proto.ID("SoundBindings_RI_" + entity.Id.Value);
            registrator.PrototypesDb.Add(new SoundBindingsProto(id, Proto.CreateStrHidden(id),
                ImmutableArray.Create(rows.ToArray()), "RecursiveIndustry/" + entity.Id.Value));
        }
        return entity;
    }
}