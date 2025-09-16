#!C:\perl\bin\perl.exe
##############################################################################
# Programa Principal
##############################################################################
use strict;
use lib qw(/Servidor/isa/modulos);

use CGI;
use Std::Config;
use Tango::Config;
use Std::Forms;
use Std::ComboOpciones;
use Std::ComboTabla;
use Std::Fecha;
use Std::Numero;
use Seg::Usuario;
use Seg::Mensaje;
use Seg::Permisos;
use Ope::Config;
use Ope::Operacion;
use Ope::Cliente;
use Ope::Documento;
use Std::HTMLObject;
use Tango::Factura;
use Tango::NC;

my $conexionbd = Std::BD->conecto(); 

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();
my @errores_empresa;

my $id_programa="altacodclasif";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $param 				= Std::Parametros->new();
my $action				= $param->getparam("action");

$Std::Config::debugging_digikol->ShowOnDebug('Accion  -> ' . $action);	
# -- --------------------------------------
# -- Obtengo los parametros de la pantalla
# -- --------------------------------------
my $forminput	= Std::Forms->new();
my $txt_errores = "";

if (!($action))
	{$action = "alta";}
&PresentoPantalla($action, $txt_errores);
	
exit 1;


sub PresentoPantalla{
	my $action 			= shift;
	my $txt_errores 	= shift;
	my $p_listado		= shift;

    ##my $cgi = CGI->new(); 

	#===== ARMO FORMULARIO  
	my $pantalla = "";
	# -- --------------------------------------
	# --  Cargo objetos
	# -- --------------------------------------
	
		
	my $camposform;
		
	if ($action eq "alta")
		{			
		
		    
			if ($param->getparam("jqueryDialogMsg")){
				my $script_msg = $Std::Config::script_dialog_show_msg;

				##$pantalla .= $script_msg;
			}
			
			my $tempform = Std::Template->new();
			my $validaciones="";
			
			$tempform->setruta($Ope::Config::formempresasoperaciones);
			$tempform->setheaderhtml(0);
			
			$camposform->{'tit_cod_clasif'} = 'C&oacute;digo de clasificaci&oacute;n';
			$camposform->{'tit_buque'} = 'Buque';

			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','cod_clasif');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='6';
			$atributos->{'maxlength'}='6';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','uppercase');
			$campoaux->setproperty('nulos','N');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'cod_clasif'}	= $campoaux->gethtml();
			
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','buque');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='40';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','uppercase');
			$campoaux->setproperty('nulos','N');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'buque'}	= $campoaux->gethtml();

					
			my $v_combo_estados 		= &ArmoComboGrupos();
			$camposform->{'grupo'}	=  $v_combo_estados->gethtml();
			
			
			$camposform->{'action_form'}	= $Ope::Config::cgialtacodclas . '?action=insert_cod_clasif';
		
			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
			
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Crear');
			$camposform->{'boton'} 	= $campoaux->gethtml();
			
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
			
			my $query      = Std::Query->new($conexionbd->conexion());

			my $sql_query_grilla = "WITH OrderedData AS (
									SELECT
										cod_clasif,
										descrip,
										base,
										id_gva81,
										CASE base
											WHEN 'ISA AR' THEN 1
											WHEN 'Navi' THEN 2
											WHEN 'Navi UY' THEN 3
											WHEN 'Cruising' THEN 4
											WHEN 'Indep UY' THEN 5
											WHEN 'ISA UY' THEN 6
										END AS base_order
									FROM
									(
										SELECT 'ISA AR' AS base, cod_clasif, descrip, id_gva81 FROM isa_2005_solo_informes.dbo.gva81 where id_gva81 > 30209
										UNION ALL
										SELECT 'Navi', cod_clasif, descrip, id_gva81 FROM Tsolis.dbo.gva81 where id_gva81 > 11592
										UNION ALL
										SELECT 'Navi UY', cod_clasif, descrip, id_gva81 FROM Tsolis_URU.dbo.gva81 where id_gva81 > 11552
										UNION ALL
										SELECT 'Cruising', cod_clasif, descrip, id_gva81 FROM Cruising_Ush.dbo.gva81 where id_gva81 > 11592
										UNION ALL
										SELECT 'Indep UY', cod_clasif, descrip, id_gva81 FROM INDEP_UY.dbo.gva81 where id_gva81 > 15112
										UNION ALL
										SELECT 'ISA UY', cod_clasif, descrip, id_gva81 FROM isa_uy.dbo.gva81 where id_gva81 > 10832
										UNION ALL
										SELECT 'Magma', cod_clasif, descrip, id_gva81 FROM magma_energy.dbo.gva81 
									) AS combined
								)
								SELECT
									cod_clasif AS 'Código',
									descrip AS 'Buque',
									-- Concatenamos las bases con un orden específico
									STUFF((SELECT ', ' + base
										FROM OrderedData AS O2
										WHERE O2.cod_clasif = O1.cod_clasif
											AND O2.descrip = O1.descrip
										ORDER BY base_order
										FOR XML PATH('')), 1, 2, '') AS base,
									MAX(id_gva81) AS max_id_gva81
								FROM OrderedData AS O1
								GROUP BY cod_clasif, descrip
								ORDER BY max_id_gva81 DESC;



								";
			my $columnas = ["Código", "Buque", "base"];
			my $width = "70";
			my $entries = "25";
			my $id_table = "isa";
			my $ordering = "false";
			my $html_table = $query->generate_html_table($sql_query_grilla, $columnas, $width, $entries, $ordering, $id_table);

			$pantalla .= "<div class='celdatextoresaltadocenter' ><p >Ultimos códigos agregados (2024 en adelante)</p></div><br>".$html_table;
			
			if ($param->getparam("jqueryDialogMsg")){
				my $script_msg = $Std::Config::script_dialog_show_msg_ok;

				##$pantalla .= $script_msg;
			}
				
		} elsif ($action eq "insert_cod_clasif") {	
					
			my $cod_clasif_input	= $forminput->getfield('cod_clasif');
			my $buque_input			= $forminput->getfield('buque');

			my @bases_cod_existente; ## array de las empresas en las que EL codigo ya existia
			my @empresas_alta_ok;    # array para bases donde la alta fue exitosa
			my @empresas_update_ok;    # Array para bases donde se actualizo el nombre de buque

		
		
			my $grupos = $forminput->getfield('grupo');

			my %grupos = (
				1 => [1, 3, 6], ##	1 => [1, 3, 6],en produ tiene que ir el 3, en desa lo saco porque esa base esta mal
				2 => [7, 8, 10],
				3 => [11],
			);
			
			my @grupos_seleccionados = split /,/, $grupos;
			
			my @sucursales;
			
			foreach my $grupo (@grupos_seleccionados) {
				if (exists $grupos{$grupo}) {
					push @sucursales, @{$grupos{$grupo}};
				}
			}
			
			foreach my $sucursal_actual (@sucursales) {
				
				my $tabla;
				my $nombre_db;
				
				if ($sucursal_actual eq '11'){
					$tabla = 'MAGMA_ENERGY.dbo.';
					$nombre_db = 'MAGMA_ENERGY';
				}
				else{
					my $sucursal_aux= Ope::Sucursal->new($conexionbd->conexion(),$sucursal_actual);
					$tabla = $sucursal_aux->getProperty('nombre_db') . "." . $sucursal_aux->getProperty('schema_db') . ".";	
	
					$nombre_db = $sucursal_aux->getProperty('nombre_db');
				}

				my $query      = Std::Query->new($conexionbd->conexion());
				my  $txtconsulta  = " select descrip from ".$tabla."gva81 where COD_CLASIF = '".$cod_clasif_input."' ";
				
				my $query_rec    = $query->queryrecord($txtconsulta);
				my $existe_registro = $query_rec->{'descrip'};
					
				if ($existe_registro and $buque_input eq $existe_registro){
					push(@bases_cod_existente, $nombre_db);
				}else{
					if ($buque_input ne $existe_registro and $existe_registro){
						my $resultado_update = &updateCodClasif($cod_clasif_input, $buque_input, $sucursal_actual, 0);
						if ($resultado_update eq "") { 
							push(@empresas_update_ok, $nombre_db);
						}						
					}else{
						my $resultado_alta = &altaCodClasif($cod_clasif_input, $buque_input, $sucursal_actual, 0);
						if ($resultado_alta eq "") { 
							push(@empresas_alta_ok, $nombre_db);
						}
					}
				}
			}
			
				if (@empresas_alta_ok) {
					my $mensaje_altas_ok = "<span class=\"" . $Std::Theme::EstiloTextoVerde . "\">El código de clasificación ".$cod_clasif_input." fue dado de alta correctamente en:<br> " . join(", ", @empresas_alta_ok)."<br><br></span>";
					$txt_errores .= $mensaje_altas_ok; 
				}
				
				if (@empresas_update_ok) {
					my $mensaje_altas_ok = "<span class=\"" . $Std::Theme::EstiloTextoVerde . "\">El nombre del buque fue actualizado en:<br> " . join(", ", @empresas_update_ok)."<br><br></span>";
					$txt_errores .= $mensaje_altas_ok; 
				}
				
				if (@bases_cod_existente) {
					my $mensaje_cod_existente = "<span class=\"" . $Std::Theme::EstiloTextoRojo . "\">El código de clasificación ".$cod_clasif_input." ya existe en:<br> " . join(", ", @bases_cod_existente)."<br><br></span>";
					$txt_errores .= $mensaje_cod_existente; 
				}
				
				my $dialogMessage = $txt_errores; 
				$dialogMessage =~ s/"/\\"/g;
				my $script = $Std::Config::script_dialog_redirect;
				$script =~ s/\{\{dialogMessage\}\}/$dialogMessage/sg; 
				$pantalla .= $script;
	
		}else { 
			$pantalla = "Acción Inválida";
		}
	
	 #===== ARMO PANTALLA

	 my $mensaje = Seg::Mensaje->new($conexionbd->conexion());
    $mensaje->setusuario($usuario);
   	$mensaje->settitulo('Código de clasificación');
   	$mensaje->setcuerpo($pantalla);
   	$mensaje->mostrar();
    
  return 1;
}

sub altaCodClasif(){
				
	my $cod_clasif 		= shift;
	my $buque 			= shift;
	my $sucursal_actual	= shift;
	my $intentos		= shift;
	
	my $tabla;
	my $nombre_db;
	
	if ($sucursal_actual eq '11'){
		$tabla = 'MAGMA_ENERGY.dbo.';
		$nombre_db = 'Magma';
	}else{
		my $sucursal_aux= Ope::Sucursal->new($conexionbd->conexion(),$sucursal_actual);
		$tabla = $sucursal_aux->getProperty('nombre_db') . "." . $sucursal_aux->getProperty('schema_db') . ".";	
		$nombre_db = $sucursal_aux->getProperty('nombre_db');
	}
	my $query      	 = Std::Query->new($conexionbd->conexion());
	my $txtconsulta  = " Select top 1 id_auditoria from ".$tabla ."auditoria order by id_auditoria desc ";
				
	my $query_rec    = $query->queryrecord($txtconsulta);
	my $id_auditoria = $query_rec->{'id_auditoria'} + 1;
	
	my $txtconsulta  = " Select top 1 id_auditoria_detalle from ".$tabla ."auditoria_detalle order by id_auditoria_detalle desc ";
				
	my $query_rec    = $query->queryrecord($txtconsulta);
	my $id_auditoria_detalle = $query_rec->{'id_auditoria_detalle'} + 1;
	
	my $txtconsulta  = " Select top 1 id_gva81 from ".$tabla ."gva81 order by id_gva81 desc ";
				
	my $query_rec    = $query->queryrecord($txtconsulta);
	my $id_gva81 = $query_rec->{'id_gva81'} + 1;	
	
	$query->inittran(); 
	my $result = "";
	
	my $queryst;
	
	$queryst.="INSERT INTO ".$tabla ."GVA81
		([FILLER]
		,[COD_CLASIF]
		,[DESCRIP]
		,[DESDE_FE]
		,[HASTA_FE]
		,[FAC]
		,[PED]
		,[COT]
		,[CRE]
		,[DEB]
		,[REC]
		,[REM]
		,[HABIL_COMP]
		,[HABIL_VENT]
		,[SOL]
		,[ORD]
		,[FCC]
		,[RMC]
		,[DEV]
		,[CRC]
		,[DBC]
		,[OPC]
		,[IMP]
		,[EMB]
		,[DES]
		,[OBSERVAC]
		,[HABIL_FONDOS]
		,[F_COBROS]
		,[F_PAGOS]
		,[F_DEPOSITO]
		,[F_BCOCAR]
		,[F_RCHP]
		,[F_RCHT]
		,[F_MOVI]
		,[F_CHD]
		,[F_CAR]
		,[COD_GVA81]
		,[ID_GVA81]
		,[CAMPOS_ADICIONALES])
	VALUES
		(NULL
		,'".$cod_clasif."'
		,'".$buque."'
		,'1800-01-01 00:00:00.000'
		,'1800-01-01 00:00:00.000'
		,1
		,1
		,1
		,1
		,1
		,1
		,0
		,1
		,1
		,0
		,1
		,1
		,0
		,0
		,1
		,1
		,1
		,0
		,0
		,0
		,''
		,0
		,0
		,0
		,0
		,0
		,0
		,0
		,0
		,0
		,0
		,'".$cod_clasif."'
		,'".$id_gva81."'
		,NULL) ";
	
	$result .= $query->ejecutatran($queryst);

## EL INSERT EN LAS TABLAS DE AUDITORIA ROMPIA LA BASE DE TANGO	
	##print ".<br><br><br>".$queryst."<br><br><br>.";
##	$queryst ="INSERT INTO ".$tabla ."AUDITORIA
##		([ID_AUDITORIA]
##		,[NOMBRE_ENTIDAD]
##		,[TIPO_ENTIDAD]
##		,[ID_ENTIDAD]
##		,[USUARIO]
##		,[TERMINAL]
##		,[FECHA]
##		,[PROCESO]
##		,[CONCEPTO]
##		,[ESTADO]
##		,[NOMBRE_ESTADO])
##	VALUES
##		('".$id_auditoria."'
##		,'GVA81'
##		,'AxCloud.Model.Domain.Ventas.GVA81'
##		,'".$id_gva81."'
##		,'isaoper-".$usuario->getProperty('id_usuario')."'
##		,'ISAGlobal-SQL01'
##		,getdate()
##		,'Clasificación de comprobantes'
##		,0
##		,4
##		,'Nuevo') ";
##	
##	$result .= $query->ejecutatran($queryst);
##		##print ".<br><br><br>".$queryst."<br><br><br>.";
##
##	$queryst ="INSERT INTO ".$tabla ."AUDITORIA_DETALLE
##		([ID_AUDITORIA_DETALLE]
##		,[ID_AUDITORIA]
##		,[CAMPO]
##		,[NOMBRE_RELACION]
##		,[ANTERIOR]
##		,[ACTUAL]
##		,[GRUPO])
##	VALUES
##		('".$id_auditoria_detalle."'
##		,'".$id_auditoria."'
##		,'COD_GVA81'
##		,NULL
##		,'".$cod_clasif."'
##		,'".$cod_clasif."'
##		,'') ";
##		##print ".<br><br><br>".$queryst."<br><br><br>.";
##
##	$result .= $query->ejecutatran($queryst);
	
		
	if ( $result eq "" ) 
	{
		$query->committran(); 
		return $result;
	}else{
		if ($intentos < 10) {
            &altaCodClasif($cod_clasif, $buque, $sucursal_actual, $intentos + 1);
        } else {
            push(@errores_empresa, $nombre_db);
            return "Error después de 10 intentos: $result";
        }
	}		
}

sub updateCodClasif(){
				
	my $cod_clasif 		= shift;
	my $buque 			= shift;
	my $sucursal_actual	= shift;
	my $intentos		= shift;
	
	my $tabla;
	my $nombre_db;
	
	if ($sucursal_actual eq '11'){
		$tabla = 'magma_energy.dbo.';
		$nombre_db = 'Magma';
	}else{
		my $sucursal_aux= Ope::Sucursal->new($conexionbd->conexion(),$sucursal_actual);
		$tabla = $sucursal_aux->getProperty('nombre_db') . "." . $sucursal_aux->getProperty('schema_db') . ".";	
		$nombre_db = $sucursal_aux->getProperty('nombre_db');
	}
	
	my $query      	 = Std::Query->new($conexionbd->conexion());
	$query->inittran(); 
	my $result = "";
	
	my $queryst;
	
	$queryst.="UPDATE ".$tabla ."GVA81
		SET descrip =  '".$buque."' 
		where cod_clasif =  '".$cod_clasif."'
		";
	
	$result .= $query->ejecutatran($queryst);
	
		
	if ( $result eq "" ) 
	{
		$query->committran(); 
		return $result;
	}else{

        push(@errores_empresa, $nombre_db);
        return "Error después de 10 intentos: $result";
        
	}		
}

sub ArmoComboGrupos {

	
	#if (!$rec_selected)
	#	{$rec_selected = "OC";}
		
	my $combotipo= Std::ComboOpciones->new('grupo','','',1);
	
	my $operacionaux	= Ope::Operacion->new($conexionbd->conexion());

	$combotipo->addopcion('1','Grupo ISA');
	$combotipo->addopcion('2','Grupo Navi');
	$combotipo->addopcion('3','Grupo Magma');
	
	return $combotipo;
}