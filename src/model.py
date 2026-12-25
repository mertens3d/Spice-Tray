import adsk.core
import adsk.fusion
import math
from . import config as S

class Model:
    def __init__(self, tracker=None, draft_run_id=None, active_design=False):
        self.app = adsk.core.Application.get()
        self.tracker = tracker
        if not active_design:
            self.app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        self.document = self.app.activeDocument
        design = adsk.fusion.Design.cast(self.app.activeProduct)
        if not self.document or not design:
            raise RuntimeError("Open a Fusion design before running SpiceTray.")
        self.design = design
        if draft_run_id and not active_design:
            try:
                from ..utils.drafts import mark_as_draft
                mark_as_draft(self.document, draft_run_id)
            except Exception:
                pass
        if tracker:
            tracker.log.operation_complete(
                "Initialization",
                "Create and mark fresh Fusion document",
                0.0,
            )
        self.root = design.rootComponent
        self.ops = adsk.fusion.FeatureOperations
        self.ol = S.LENGTH + 2*S.END_WALL
        self.ow = S.WIDTH + 2*S.SIDE_WALL
        self.h = S.FLOOR + S.DEPTH
        self.ir = max(0.2, S.CORNER_RADIUS-min(S.END_WALL,S.SIDE_WALL))

    @staticmethod
    def val(n):
        return adsk.core.ValueInput.createByReal(n/10)

    @staticmethod
    def identity_transform():
        return adsk.core.Matrix3D.create()

    def plane(self, base, offset):
        if abs(offset)<1e-8: return base
        pi=self.root.constructionPlanes.createInput()
        pi.setByOffset(base,self.val(offset))
        plane=self.root.constructionPlanes.add(pi)
        plane.isLightBulbOn=False
        return plane

    @staticmethod
    def point(x,y):
        return adsk.core.Point3D.create(x/10,y/10,0)

    def polygon(self,s,points):
        for a,b in zip(points,points[1:]+points[:1]):
            if a.distanceTo(b)>1e-7:
                s.sketchCurves.sketchLines.addByTwoPoints(a,b)

    def rect(self,x,y,w,h,z,r=0):
        s=self.root.sketches.add(self.plane(self.root.xYConstructionPlane,z))
        p=self.point
        r=min(r,w/2-0.01,h/2-0.01)
        if r<=0.01:
            self.polygon(s,[p(x,y),p(x+w,y),p(x+w,y+h),p(x,y+h)])
        else:
            lines=s.sketchCurves.sketchLines
            arcs=s.sketchCurves.sketchArcs
            for a,b in [((x+r,y),(x+w-r,y)),((x+w,y+r),(x+w,y+h-r)),((x+w-r,y+h),(x+r,y+h)),((x,y+h-r),(x,y+r))]:
                lines.addByTwoPoints(p(*a),p(*b))
            for cx,cy,sx,sy in [(x+w-r,y+r,x+w-r,y),(x+w-r,y+h-r,x+w,y+h-r),(x+r,y+h-r,x+r,y+h),(x+r,y+r,x,y+r)]:
                arcs.addByCenterStartSweep(p(cx,cy),p(sx,sy),math.pi/2)
        return s

    def rounded_left_end_rect(self,x,y,w,h,z,r=0):
        """Rectangle with rounding only on the X=0 exterior end, leaving the seam square."""
        s=self.root.sketches.add(self.plane(self.root.xYConstructionPlane,z))
        p=self.point
        r=min(r,w/2-0.01,h/2-0.01)
        if r<=0.01:
            self.polygon(s,[p(x,y),p(x+w,y),p(x+w,y+h),p(x,y+h)])
            return s
        lines=s.sketchCurves.sketchLines
        arcs=s.sketchCurves.sketchArcs
        lines.addByTwoPoints(p(x+r,y),p(x+w,y))
        lines.addByTwoPoints(p(x+w,y),p(x+w,y+h))
        lines.addByTwoPoints(p(x+w,y+h),p(x+r,y+h))
        lines.addByTwoPoints(p(x,y+h-r),p(x,y+r))
        arcs.addByCenterStartSweep(p(x+r,y+r),p(x,y+r),math.pi/2)
        arcs.addByCenterStartSweep(p(x+r,y+h-r),p(x+r,y+h),math.pi/2)
        return s

    def extrude(self,s,distance,operation,participant_bodies=None):
        import time
        if self.tracker:
            self.tracker.log.operation_start(
                "Boolean operations",
                f"Evaluate sketch profiles and extrude {distance:.3f} mm",
            )
            adsk.doEvents()
            started=time.monotonic()
        if s.profiles.count==0: raise RuntimeError('Sketch has no closed profile')
        profiles=adsk.core.ObjectCollection.create()
        for i in range(s.profiles.count): profiles.add(s.profiles.item(i))
        ex=self.root.features.extrudeFeatures
        ei=ex.createInput(profiles,operation)
        ei.setDistanceExtent(False,self.val(distance))
        if participant_bodies is not None:
            ei.participantBodies=participant_bodies
        f=ex.add(ei)
        s.isVisible=False
        if self.tracker:
            self.tracker.log.operation_complete(
                "Boolean operations",
                f"Extrude {distance:.3f} mm",
                time.monotonic()-started,
            )
            adsk.doEvents()
        return f

    def loft(self,sections,operation):
        lofts=self.root.features.loftFeatures
        li=lofts.createInput(operation)
        sketches=[self.rect(*section) for section in sections]
        for s in sketches: li.loftSections.add(s.profiles.item(0))
        li.isSolid=True
        f=lofts.add(li)
        for s in sketches: s.isVisible=False
        return f

    def wall_sketch(self,axis,coordinate):
        base=self.root.xZConstructionPlane if axis=='Y' else self.root.yZConstructionPlane
        n=base.geometry.normal
        component=n.y if axis=='Y' else n.x
        s=self.root.sketches.add(self.plane(base,coordinate/component))
        return s

    def wall_polygon(self,s,axis,coordinate,points):
        def convert(u,z):
            xyz=(u,coordinate,z) if axis=='Y' else (coordinate,u,z)
            return s.modelToSketchSpace(adsk.core.Point3D.create(*(v/10 for v in xyz)))
        self.polygon(s,[convert(*p) for p in points])

    def wall_cut(self,s,axis,direction,distance):
        if not s.profiles.count:
            s.isVisible=False
            return
        # Determine actual sketch normal from its local axes.
        t=s.transform
        n=adsk.core.Vector3D.create(0,0,1)
        n.transformBy(t)
        component=n.y if axis=='Y' else n.x
        self.extrude(s,distance*direction/component,self.ops.CutFeatureOperation)
