#!C:\perl\bin\perl.exe
##############################################################################
# Programa Principal
##############################################################################
use strict;
use lib qw(/Servidor/isa/modulos);

use CGI;
use Std::Config;
use Tango::Config;
use Tango::OC;
use Tango::Recibo;
use Std::Forms;
use Std::ComboOpciones;
use Std::ComboTabla;
use Std::Fecha;
use Std::Hora;
use Std::Numero;
use Seg::Usuario;
use Seg::Mensaje;
use Seg::Permisos;
use Ope::Config;
use Ope::Cliente;
use Ope::Buque;
use Ope::Operacion;
use Ope::Calculos;
use Std::HTMLObject;
#=================================================================================

print "Content-type: text/html\n\n";
my $conexionbd 	= Std::BD->conecto(); 


open (FH,"<facturas.txt");
my @listafacturas = <FH>;
foreach my $linea (@listafacturas)
	{
		my ($tcomarch, $ncomarch, $codprovearch, $fechaarch) = split(/\|/, $linea);
		if ($tcomarch eq 'FAC') {
			&procesoFac($codprovearch, $tcomarch, $ncomarch, $fechaarch);
		} elsif ( $tcomarch eq 'N/C') {
			&procesoNC($codprovearch, $tcomarch, $ncomarch, $fechaarch);
		}
	}

print "<br><br><strong>Fin Cocinada</strong>";
	

###########################################
# Cargo tabla de totales
###########################################
sub procesoFac(){
	my $cod_provee 	= shift;
	my $t_comp 		= shift;
	my $n_comp 		= shift;
	my $fecha_ok 	= shift; 		# dd-mm-yyyy
	
	print "Ejecuto para FAC --> $t_comp - $n_comp - $cod_provee - $fecha_ok<br>";

	my $queryupdates	= Std::Query->new($conexionbd->conexion());

	my $query_ini="select *
				from isa_comprobantes_cpa_tango
				where t_comp='" . $t_comp . "'
				and n_comp = '" . $n_comp . "'
				and cod_provee = '" . $cod_provee . "'";

	my $queryncomp		= Std::Query->new($conexionbd->conexion());
	my $comprobante 	= $queryncomp->queryrecord($query_ini);

	print "<BR>Ejecuto: " . $query_ini;
	print "<BR>Obtengo: " . $comprobante->{'NCOMP_IN_C'};


	my $queryupdate_ini="	update isa_comprobantes_cpa_tango 
								set fecha_cont = '" . $fecha_ok . "' , 
								    fecha_emis=  '" . $fecha_ok . "' 
								where ncomp_in_c = " . $comprobante->{'NCOMP_IN_C'};

	print "<BR>Ejecuto: " . $queryupdate_ini;

	$queryupdates->ejecuta($queryupdate_ini);

	my $queryupdate_rengl="	update isa_comprobantes_rengl_tango
								set fecha_mov =  '" . $fecha_ok . "' 
								where ncomp_in_c = " . $comprobante->{'NCOMP_IN_C'};

	print "<BR>Ejecuto: " . $queryupdate_rengl;
	$queryupdates->ejecuta($queryupdate_rengl);			


	my $queryupdate_cuotas="	update isa_cuotas_fac_tango 
								set fecha_vto =  CONVERT(datetime, '" . $fecha_ok  . "') + 15
								where t_comp='" . $t_comp . "'
								and n_comp = '" . $n_comp . "'
								and cod_provee = '" . $cod_provee . "'";

	print "<BR>Ejecuto: " . $queryupdate_cuotas;
	$queryupdates->ejecuta($queryupdate_cuotas);			



	my $query_stock="select *
				from isa_cab_movstock_tango 
				where t_comp='" . $t_comp . "'
				and n_comp = '" . $n_comp . "'
				and cod_pro_cl = '" . $cod_provee . "'";

	my $queryncompintstck	= Std::Query->new($conexionbd->conexion());
	my $compstk				= $queryncompintstck->queryrecord($query_stock);
	print "<BR>Ejecuto: " . $query_stock;
	print "<BR>Obtengo: " . $compstk->{'NCOMP_IN_S'};

	my $queryupdate_movstk="	update isa_cab_movstock_tango 
								set fecha_mov =  '" . $fecha_ok . "' 
								where t_comp='" . $t_comp . "'
								and n_comp = '" . $n_comp . "'
								and cod_pro_cl  = '" . $cod_provee . "'";

	print "<BR>Ejecuto: " . $queryupdate_movstk;
	$queryupdates->ejecuta($queryupdate_movstk);			

	my $queryupdate_detstk="	update isa_det_movstock_tango 
								set fecha_mov =  '" . $fecha_ok . "' 
								where ncomp_in_s = '" . $compstk->{'NCOMP_IN_S'} . "'";

	print "<BR>Ejecuto: " . $queryupdate_detstk;
	$queryupdates->ejecuta($queryupdate_detstk);			

	return;
}



###########################################
# Cargo tabla de totales
###########################################
sub procesoNC(){
	my $cod_provee 	= shift;
	my $t_comp 		= shift;
	my $n_comp 		= shift;
	my $fecha_ok 	= shift; 		# dd-mm-yyyy

	print "Ejecuto para N/C --> $t_comp - $n_comp - $cod_provee - $fecha_ok<br>";
	
	
	my $queryupdates	= Std::Query->new($conexionbd->conexion());

	my $query_ini="select *
				from isa_comprobantes_cpa_tango
				where t_comp='" . $t_comp . "'
				and n_comp = '" . $n_comp . "'
				and cod_provee = '" . $cod_provee . "'";

	my $queryncomp		= Std::Query->new($conexionbd->conexion());
	my $comprobante 	= $queryncomp->queryrecord($query_ini);

	print "<BR>Ejecuto: " . $query_ini;
	print "<BR>Obtengo: " . $comprobante->{'NCOMP_IN_C'};


	my $queryupdate_ini="	update isa_comprobantes_cpa_tango 
								set fecha_cont = '" . $fecha_ok . "' , 
								    fecha_emis=  '" . $fecha_ok . "' 
								where ncomp_in_c = " . $comprobante->{'NCOMP_IN_C'};

	print "<BR>Ejecuto: " . $queryupdate_ini;

	$queryupdates->ejecuta($queryupdate_ini);

	my $queryupdate_rengl="	update isa_nc_rengl_tango
								set fecha_mov =  '" . $fecha_ok . "' 
								where ncomp_in_c = " . $comprobante->{'NCOMP_IN_C'};

	print "<BR>Ejecuto: " . $queryupdate_rengl;
	$queryupdates->ejecuta($queryupdate_rengl);			


	return;
}